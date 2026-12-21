<?php
/**
 * Launch switches (Site settings → Integrations), the WordPress twin of tools/integrations.py:
 *   gtm_id          Consent Mode v2 defaults (all denied until the visitor agrees) + the GTM container.
 *   cookiebot_cbid  The Cookiebot banner, loaded before GTM.
 *   booking_url     “Prefer to choose a time yourself?” link under the visit forms.
 *   social_*        LinkedIn / Facebook / Google pills next to Instagram in the footer, and in LocalBusiness sameAs.
 *   nexudus_*       Hot Desk “Book now” link; Virtual Office → “Buy online” when set.
 * The forms always send to the theme's endpoint (inc/leads.php → /wp-json/resves/v1/lead), with a spam trap.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

function resves_int( $name ) {
	return trim( (string) resves_opt( $name, 'en' ) );
}

function resves_int_text( $key ) {
	$t = array(
		'en' => array(
			'error'    => 'Sorry, your message did not send. Please try again, or write to us on WhatsApp.',
			'calendar' => 'Prefer to choose a time yourself? Open our calendar',
			'buy'      => 'Buy online',
			'trap'     => 'Leave this field empty',
		),
		'pt' => array(
			'error'    => 'Lamentamos, a mensagem não foi enviada. Tenta novamente ou escreve-nos pelo WhatsApp.',
			'calendar' => 'Preferes escolher a hora? Abre o nosso calendário',
			'buy'      => 'Comprar online',
			'trap'     => 'Deixa este campo vazio',
		),
	);
	return $t[ resves_lang() ][ $key ];
}

/* Consent defaults, Cookiebot, GTM: first thing in <head>. */
add_action(
	'wp_head',
	function () {
		$gtm = resves_int( 'gtm_id' );
		$cb  = resves_int( 'cookiebot_cbid' );
		if ( ! $gtm && ! $cb ) {
			return;
		}
		echo "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500});gtag('set','ads_data_redaction',true);gtag('set','url_passthrough',true);</script>\n";
		if ( $cb ) {
			echo '<script id="Cookiebot" src="https://consent.cookiebot.com/uc.js" data-cbid="' . esc_attr( $cb ) . '" data-culture="' . esc_attr( strtoupper( resves_lang() ) ) . '"></script>' . "\n";
		}
		if ( $gtm ) {
			echo "<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f)})(window,document,'script','dataLayer'," . wp_json_encode( $gtm ) . ");</script>\n";
		}
	},
	0
);

add_action(
	'wp_body_open',
	function () {
		$gtm = resves_int( 'gtm_id' );
		if ( $gtm ) {
			echo '<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=' . esc_attr( rawurlencode( $gtm ) ) . '" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>';
		}
	}
);

/* Forms, footer pills, Nexudus links: applied to the finished page, as the static build does. */
add_action(
	'template_redirect',
	function () {
		if ( is_admin() || wp_doing_ajax() || is_feed() || ( defined( 'REST_REQUEST' ) && REST_REQUEST ) ) {
			return;
		}
		ob_start( 'resves_integrations_filter' );
	}
);

function resves_integrations_filter( $html ) {
	if ( false === strpos( (string) $html, '</html>' ) ) {
		return $html;
	}
	return resves_int_nexudus( resves_int_social( resves_int_forms( $html ) ) );
}

function resves_int_forms( $html ) {
	$url = rest_url( 'resves/v1/lead' );
	$cal = resves_int( 'booking_url' );
	return preg_replace_callback(
		'#(<form\b[^>]*\bdata-validate\b[^>]*>)(.*?)</form>#s',
		function ( $m ) use ( $url, $cal ) {
			$tag    = $m[1];
			$body   = $m[2];
			$thanks = preg_match( '/action="([^"]*)"/', $tag, $a ) ? $a[1] : '';
			$tag    = preg_replace( '/\saction="[^"]*"/', '', $tag );
			$tag    = substr( $tag, 0, -1 ) . ' action="' . esc_url( $url ) . '" method="post" data-endpoint="' . esc_url( $url ) . '" data-thanks="' . esc_attr( $thanks ) . '" data-error-text="' . esc_attr( resves_int_text( 'error' ) ) . '">';
			$body  .= '<div class="visually-hidden" aria-hidden="true"><label>' . esc_html( resves_int_text( 'trap' ) ) . ' <input type="text" name="website" value="" tabindex="-1" autocomplete="off"></label></div>'
				. '<input type="hidden" name="thanks" value="' . esc_attr( $thanks ) . '">';
			if ( $cal && ( false !== strpos( $body, 'name="service" value="visit"' ) || false !== strpos( $tag, 'data-visit-form' ) ) ) {
				$body .= '<p class="form__alt"><a href="' . esc_url( $cal ) . '" data-booking target="_blank" rel="noopener">' . esc_html( resves_int_text( 'calendar' ) ) . '</a></p>';
			}
			return $tag . $body . '</form>';
		},
		$html
	);
}

function resves_int_social( $html ) {
	$social = array(
		'linkedin' => array( 'bi-in', 'LinkedIn' ),
		'facebook' => array( 'bi-fb', 'Facebook' ),
		'google'   => array( 'bi-g', 'Google' ),
	);
	$links  = array();
	foreach ( $social as $k => $v ) {
		$u = resves_int( 'social_' . $k );
		if ( $u ) {
			$links[ $k ] = $u;
		}
	}
	if ( ! $links ) {
		return $html;
	}
	$pills = '';
	foreach ( $links as $k => $u ) {
		$pills .= '<a class="fe__wa fe__ig" href="' . esc_url( $u ) . '" rel="noopener"><svg class="bi" aria-hidden="true" focusable="false"><use href="#' . $social[ $k ][0] . '"/></svg>' . $social[ $k ][1] . '</a>';
	}
	$html = preg_replace( '#(<a class="fe__wa fe__ig" href="[^"]*instagram\.com[^"]*"[^>]*>.*?</a>)#s', '$1' . str_replace( '$', '\$', $pills ), $html, 1 );
	return preg_replace_callback(
		'#"sameAs":(\[[^\]]*\])#',
		function ( $m ) use ( $links ) {
			$cur = json_decode( $m[1], true );
			$cur = is_array( $cur ) ? $cur : array();
			return '"sameAs":' . wp_json_encode( array_values( array_unique( array_merge( $cur, array_values( $links ) ) ) ), JSON_UNESCAPED_SLASHES );
		},
		$html
	);
}

function resves_int_nexudus( $html ) {
	$hot = resves_int( 'nexudus_hot_desk' );
	$html = preg_replace_callback(
		'#<a ([^>]*?)href="(https://portal\.resvescowork\.pt/[^"]*)"#',
		function ( $m ) use ( $hot ) {
			return '<a ' . $m[1] . 'href="' . esc_url( $hot ? $hot : $m[2] ) . '" data-product="hot-desk"';
		},
		$html
	);
	$vo = resves_int( 'nexudus_virtual_office' );
	if ( $vo && preg_match( '/>(?:Virtual Office|Escritório Virtual|Virtual office|Escritório virtual)</', $html, $h, PREG_OFFSET_CAPTURE ) ) {
		if ( preg_match( '#<a ([^>]*?)href="[^"]*(?:\#contact|/contact/|/contacto/)"([^>]*)>(.*?)</a>#s', $html, $m, PREG_OFFSET_CAPTURE, $h[0][1] ) ) {
			$label = preg_replace( '/(Contact us|Contacta-nos|Contacte-nos)/', resves_int_text( 'buy' ), $m[3][0] );
			$new   = '<a ' . $m[1][0] . 'href="' . esc_url( $vo ) . '" data-product="virtual-office"' . $m[2][0] . '>' . $label . '</a>';
			$html  = substr_replace( $html, $new, $m[0][1], strlen( $m[0][0] ) );
		}
	}
	return $html;
}
