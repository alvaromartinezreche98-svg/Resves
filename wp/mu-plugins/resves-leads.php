<?php
/**
 * Plugin Name: Resvés — enquiries (visit + quote forms)
 * Description: Receives the site's two forms at /wp-json/resves/v1/lead, keeps every entry in WordPress (Enquiries), emails the team, and deletes entries after the retention period. No form plugin needed.
 * Version: 1.0.0
 *
 * Install: copy this file to wp-content/mu-plugins/ (loads by itself, cannot be switched off by mistake).
 * Settings (ACF Site settings, read with resves_opt() from inc/resves-acf.php when present):
 *   form_recipient           where entries are emailed (falls back to the WordPress admin email)
 *   leads_retention_months   entries older than this are deleted nightly (default 24)
 * Front end: design-system/components.js posts the form with fetch (Accept: application/json) and goes to the
 * thank-you page the server returns. Without JavaScript the browser posts here directly and is sent on with a 303.
 * Field list and events: docs/BOOKING_ARCHITECTURE.md §3 and §5. Deliverability: send through SMTP with SPF/DKIM
 * for resvescowork.pt (e.g. WP Mail SMTP), otherwise wp_mail() from shared hosting often lands in spam.
 */

defined( 'ABSPATH' ) || exit;

const RESVES_LEAD_CPT = 'resves_lead';

/** Thank-you pages per form and language. Anything else sent as "thanks" is ignored. */
function resves_lead_thanks( $kind, $lang ) {
	$map = array(
		'visit' => array( 'en' => '/thank-you/visit/', 'pt' => '/pt/obrigado/visita/' ),
		'quote' => array( 'en' => '/thank-you/quote/', 'pt' => '/pt/obrigado/proposta/' ),
	);
	return home_url( $map[ $kind ][ $lang ] );
}

function resves_lead_setting( $name, $fallback = null ) {
	$v = function_exists( 'resves_opt' ) ? resves_opt( $name, 'en' ) : null;
	return ( null === $v || '' === $v || false === $v ) ? $fallback : $v;
}

/** Every field the forms can send: name => max length. Unknown fields are dropped. */
function resves_lead_fields() {
	return array(
		'service'      => 40,
		'name'         => 120,
		'email'        => 190,
		'company'      => 160,
		'team_size'    => 20,
		'move_in'      => 40,
		'need'         => 40,
		'date'         => 40,
		'time'         => 40,
		'office'       => 40,
		'message'      => 3000,
		'privacy'      => 5,
		'page'         => 200,
		'lang'         => 2,
		'landing_page' => 200,
		'referrer'     => 300,
		'utm_source'   => 200,
		'utm_medium'   => 200,
		'utm_campaign' => 200,
		'utm_term'     => 200,
		'utm_content'  => 200,
		'gclid'        => 200,
		'gbraid'       => 200,
		'wbraid'       => 200,
		'fbclid'       => 200,
	);
}

/* ------------------------------------------------------------------ storage: a private post type, read-only list */
add_action(
	'init',
	function () {
		register_post_type(
			RESVES_LEAD_CPT,
			array(
				'labels'          => array(
					'name'          => __( 'Enquiries', 'resves' ),
					'singular_name' => __( 'Enquiry', 'resves' ),
					'menu_name'     => __( 'Enquiries', 'resves' ),
					'all_items'     => __( 'All enquiries', 'resves' ),
				),
				'public'          => false,
				'show_ui'         => true,
				'show_in_menu'    => true,
				'show_in_rest'    => false,
				'menu_icon'       => 'dashicons-email-alt',
				'menu_position'   => 26,
				'supports'        => array( 'title' ),
				'capability_type' => 'page',
				'capabilities'    => array( 'create_posts' => 'do_not_allow' ),
				'map_meta_cap'    => true,
			)
		);
	}
);

/* ------------------------------------------------------------------------------------------------- the endpoint */
add_action(
	'rest_api_init',
	function () {
		register_rest_route(
			'resves/v1',
			'/lead',
			array(
				'methods'             => 'POST',
				'callback'            => 'resves_lead_receive',
				'permission_callback' => '__return_true',
			)
		);
	}
);

function resves_lead_reply( WP_REST_Request $req, $ok, $redirect, $message = '', $status = 200 ) {
	$wants_json = false !== stripos( (string) $req->get_header( 'accept' ), 'application/json' );
	if ( $wants_json ) {
		return new WP_REST_Response( array( 'ok' => $ok, 'redirect' => $redirect, 'message' => $message ), $status );
	}
	// No JavaScript: send the browser on. A failed send goes back to the form page with ?form=error.
	$res = new WP_REST_Response( null, 303 );
	$res->header( 'Location', $redirect );
	return $res;
}

function resves_lead_receive( WP_REST_Request $req ) {
	$in = array();
	foreach ( resves_lead_fields() as $name => $max ) {
		$raw           = (string) $req->get_param( $name );
		$in[ $name ]   = 'message' === $name ? sanitize_textarea_field( $raw ) : sanitize_text_field( $raw );
		$in[ $name ]   = mb_substr( $in[ $name ], 0, $max );
	}
	$lang = 'pt' === $in['lang'] ? 'pt' : 'en';
	$kind = ( '' === $in['service'] || 'visit' === $in['service'] ) ? 'visit' : 'quote';
	$back = home_url( '' !== $in['page'] && 0 === strpos( $in['page'], '/' ) ? $in['page'] : ( 'pt' === $lang ? '/pt/' : '/' ) );
	$back = add_query_arg( 'form', 'error', $back );

	// 1 · spam trap: a filled hidden field looks like a success to the bot, nothing is kept or sent
	if ( '' !== trim( (string) $req->get_param( 'website' ) ) ) {
		return resves_lead_reply( $req, true, resves_lead_thanks( $kind, $lang ) );
	}

	// 2 · at most 6 entries per visitor per 10 minutes (IP is hashed, never stored)
	$ip   = isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '';
	$rkey = 'resves_lead_' . substr( hash_hmac( 'sha256', $ip, wp_salt( 'nonce' ) ), 0, 20 );
	$hits = (int) get_transient( $rkey );
	if ( $hits >= 6 ) {
		return resves_lead_reply( $req, false, $back, 'Too many messages. Please try again in a few minutes.', 429 );
	}
	set_transient( $rkey, $hits + 1, 10 * MINUTE_IN_SECONDS );

	// 3 · the same checks as the form itself
	$errors = array();
	if ( '' === $in['name'] ) {
		$errors[] = 'name';
	}
	if ( ! is_email( $in['email'] ) ) {
		$errors[] = 'email';
	}
	if ( '' === $in['privacy'] ) {
		$errors[] = 'privacy';
	}
	if ( $errors ) {
		return resves_lead_reply( $req, false, $back, 'Missing: ' . implode( ', ', $errors ), 422 );
	}

	// 4 · keep it in WordPress first, so nothing is lost if the email fails
	$label = 'visit' === $kind ? 'Visit' : 'Quote';
	$title = sprintf( '%s · %s · %s', $label, $in['name'], wp_date( 'Y-m-d H:i' ) );
	$id    = wp_insert_post(
		array(
			'post_type'   => RESVES_LEAD_CPT,
			'post_status' => 'private',
			'post_title'  => $title,
		),
		true
	);
	if ( is_wp_error( $id ) ) {
		return resves_lead_reply( $req, false, $back, 'Could not save.', 500 );
	}
	foreach ( $in as $k => $v ) {
		if ( '' !== $v ) {
			update_post_meta( $id, $k, $v );
		}
	}
	update_post_meta( $id, '_kind', $kind );

	// 5 · email the team (reply goes straight to the visitor)
	$to   = resves_lead_setting( 'form_recipient', get_option( 'admin_email' ) );
	$body = resves_lead_text( $in, $kind ) . "\n\n" . admin_url( 'post.php?post=' . $id . '&action=edit' );
	$sent = wp_mail(
		$to,
		sprintf( '[Resvés] %s request · %s', $label, $in['name'] ),
		$body,
		array( 'Reply-To: ' . str_replace( array( "\r", "\n", '<', '>' ), '', $in['name'] ) . ' <' . $in['email'] . '>' )
	);
	update_post_meta( $id, '_mail_sent', $sent ? 'yes' : 'no' );

	return resves_lead_reply( $req, true, add_query_arg( 'sent', '1', resves_lead_thanks( $kind, $lang ) ) );
}

/** The entry as readable lines (email body and the edit screen). */
function resves_lead_text( $in, $kind ) {
	$labels = array(
		'name'         => 'Name',
		'email'        => 'Email',
		'company'      => 'Company',
		'need'         => 'Looking for',
		'office'       => 'Office',
		'team_size'    => 'Team size',
		'move_in'      => 'Move-in',
		'date'         => 'Preferred day',
		'time'         => 'Preferred time',
		'message'      => 'Message',
		'lang'         => 'Language',
		'page'         => 'Sent from',
		'landing_page' => 'First page',
		'referrer'     => 'Came from',
		'utm_source'   => 'utm_source',
		'utm_medium'   => 'utm_medium',
		'utm_campaign' => 'utm_campaign',
		'utm_term'     => 'utm_term',
		'utm_content'  => 'utm_content',
		'gclid'        => 'Google Ads click (gclid)',
		'gbraid'       => 'gbraid',
		'wbraid'       => 'wbraid',
		'fbclid'       => 'Meta click (fbclid)',
	);
	$out = array( 'visit' === $kind ? 'New visit request' : 'New quote request', '' );
	foreach ( $labels as $k => $l ) {
		if ( isset( $in[ $k ] ) && '' !== $in[ $k ] ) {
			$out[] = $l . ': ' . $in[ $k ];
		}
	}
	return implode( "\n", $out );
}

/* --------------------------------------------------------------------- admin: what the team sees in Enquiries */
add_filter(
	'manage_' . RESVES_LEAD_CPT . '_posts_columns',
	function () {
		return array(
			'title'  => __( 'Enquiry', 'resves' ),
			'email'  => __( 'Email', 'resves' ),
			'source' => __( 'Source', 'resves' ),
			'mail'   => __( 'Emailed', 'resves' ),
			'date'   => __( 'Date', 'resves' ),
		);
	}
);
add_action(
	'manage_' . RESVES_LEAD_CPT . '_posts_custom_column',
	function ( $col, $id ) {
		if ( 'email' === $col ) {
			$e = get_post_meta( $id, 'email', true );
			echo '<a href="mailto:' . esc_attr( $e ) . '">' . esc_html( $e ) . '</a>';
		} elseif ( 'source' === $col ) {
			$src = get_post_meta( $id, 'gclid', true ) ? 'Google Ads' : ( get_post_meta( $id, 'fbclid', true ) ? 'Meta Ads' : get_post_meta( $id, 'utm_source', true ) );
			echo esc_html( $src ? $src : '—' );
		} elseif ( 'mail' === $col ) {
			echo 'no' === get_post_meta( $id, '_mail_sent', true ) ? '<strong>' . esc_html__( 'Failed', 'resves' ) . '</strong>' : '✓';
		}
	},
	10,
	2
);
add_action(
	'add_meta_boxes_' . RESVES_LEAD_CPT,
	function ( $post ) {
		add_meta_box(
			'resves-lead',
			__( 'Details', 'resves' ),
			function ( $post ) {
				$in = array();
				foreach ( array_keys( resves_lead_fields() ) as $k ) {
					$in[ $k ] = (string) get_post_meta( $post->ID, $k, true );
				}
				echo '<pre style="white-space:pre-wrap;font:inherit">' . esc_html( resves_lead_text( $in, get_post_meta( $post->ID, '_kind', true ) ) ) . '</pre>';
			},
			null,
			'normal',
			'high'
		);
	}
);

/* CSV export: Enquiries → "Export CSV" button above the list */
add_action(
	'manage_posts_extra_tablenav',
	function ( $which ) {
		if ( 'top' !== $which || RESVES_LEAD_CPT !== get_current_screen()->post_type ) {
			return;
		}
		$url = wp_nonce_url( admin_url( 'admin-post.php?action=resves_leads_csv' ), 'resves_leads_csv' );
		echo '<a class="button" href="' . esc_url( $url ) . '">' . esc_html__( 'Export CSV', 'resves' ) . '</a>';
	}
);
add_action(
	'admin_post_resves_leads_csv',
	function () {
		if ( ! current_user_can( 'edit_pages' ) || ! check_admin_referer( 'resves_leads_csv' ) ) {
			wp_die( 'Not allowed' );
		}
		$cols = array_merge( array( 'date', 'kind' ), array_keys( resves_lead_fields() ) );
		header( 'Content-Type: text/csv; charset=utf-8' );
		header( 'Content-Disposition: attachment; filename=resves-enquiries-' . gmdate( 'Y-m-d' ) . '.csv' );
		$out = fopen( 'php://output', 'w' );
		fwrite( $out, "\xEF\xBB\xBF" ); // Excel reads the accents
		fputcsv( $out, $cols );
		$ids = get_posts( array( 'post_type' => RESVES_LEAD_CPT, 'post_status' => 'any', 'numberposts' => -1, 'fields' => 'ids' ) );
		foreach ( $ids as $id ) {
			$row = array( get_the_date( 'Y-m-d H:i', $id ), get_post_meta( $id, '_kind', true ) );
			foreach ( array_keys( resves_lead_fields() ) as $k ) {
				$v     = (string) get_post_meta( $id, $k, true );
				$row[] = preg_match( '/^[=+\-@]/', $v ) ? "'" . $v : $v; // no formulas in spreadsheets
			}
			fputcsv( $out, $row );
		}
		fclose( $out );
		exit;
	}
);

/* ------------------------------------------------------------------------- retention: delete old entries nightly */
add_action(
	'init',
	function () {
		if ( ! wp_next_scheduled( 'resves_leads_prune' ) ) {
			wp_schedule_event( time() + HOUR_IN_SECONDS, 'daily', 'resves_leads_prune' );
		}
	}
);
add_action(
	'resves_leads_prune',
	function () {
		$months = max( 1, (int) resves_lead_setting( 'leads_retention_months', 24 ) );
		$old    = get_posts(
			array(
				'post_type'   => RESVES_LEAD_CPT,
				'post_status' => 'any',
				'numberposts' => 200,
				'fields'      => 'ids',
				'date_query'  => array( array( 'before' => $months . ' months ago' ) ),
			)
		);
		foreach ( $old as $id ) {
			wp_delete_post( $id, true );
		}
	}
);

/* ------------------------------------------- GDPR: Tools → Export / Erase Personal Data find entries by email */
function resves_lead_ids_for( $email ) {
	return get_posts(
		array(
			'post_type'   => RESVES_LEAD_CPT,
			'post_status' => 'any',
			'numberposts' => -1,
			'fields'      => 'ids',
			'meta_key'    => 'email', // phpcs:ignore WordPress.DB.SlowDBQuery
			'meta_value'  => $email,  // phpcs:ignore WordPress.DB.SlowDBQuery
		)
	);
}
add_filter(
	'wp_privacy_personal_data_exporters',
	function ( $exporters ) {
		$exporters['resves-leads'] = array(
			'exporter_friendly_name' => __( 'Resvés enquiries', 'resves' ),
			'callback'               => function ( $email ) {
				$data = array();
				foreach ( resves_lead_ids_for( $email ) as $id ) {
					$items = array();
					foreach ( array_keys( resves_lead_fields() ) as $k ) {
						$v = get_post_meta( $id, $k, true );
						if ( '' !== $v ) {
							$items[] = array( 'name' => $k, 'value' => $v );
						}
					}
					$data[] = array( 'group_id' => 'resves-leads', 'group_label' => __( 'Enquiries', 'resves' ), 'item_id' => 'lead-' . $id, 'data' => $items );
				}
				return array( 'data' => $data, 'done' => true );
			},
		);
		return $exporters;
	}
);
add_filter(
	'wp_privacy_personal_data_erasers',
	function ( $erasers ) {
		$erasers['resves-leads'] = array(
			'eraser_friendly_name' => __( 'Resvés enquiries', 'resves' ),
			'callback'             => function ( $email ) {
				$ids = resves_lead_ids_for( $email );
				foreach ( $ids as $id ) {
					wp_delete_post( $id, true );
				}
				return array( 'items_removed' => count( $ids ), 'items_retained' => false, 'messages' => array(), 'done' => true );
			},
		);
		return $erasers;
	}
);
