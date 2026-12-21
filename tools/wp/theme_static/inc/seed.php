<?php
/**
 * WP-CLI: wp resves seed — fills a fresh install with the site as designed (seed/content.json, from tools/wp/build.py).
 *
 *   wp resves seed                 pages (EN + PT), Site settings, media, blog posts
 *   wp resves seed --only=options  just one part: pages | options | posts
 *   wp resves seed --dry-run       say what would happen
 *
 * Safe to run again: pages are found by their key (meta _resves_key + language) and updated, media by source file.
 * Needs ACF Pro / SCF; Polylang for the Portuguese pages (without it only the English pages are made).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

class Resves_Seed_Command {

	/** @var array */
	private $data = array();

	/** @var array media cache: source path → attachment ID */
	private $media = array();

	/** @var bool */
	private $dry = false;

	/** @var array page key → lang → ID */
	private $pages = array();

	/**
	 * Fill the site with the designed content.
	 *
	 * ## OPTIONS
	 *
	 * [--only=<part>]
	 * : pages, options or posts.
	 *
	 * [--dry-run]
	 * : Only list what would be done.
	 *
	 * @param array $args       Positional.
	 * @param array $assoc_args Flags.
	 */
	public function __invoke( $args, $assoc_args ) {
		if ( ! function_exists( 'update_field' ) ) {
			WP_CLI::error( 'ACF Pro (or Secure Custom Fields) must be active.' );
		}
		$file = get_template_directory() . '/seed/content.json';
		$this->data = json_decode( (string) file_get_contents( $file ), true ); // phpcs:ignore WordPress.WP.AlternativeFunctions
		if ( ! is_array( $this->data ) ) {
			WP_CLI::error( 'Cannot read ' . $file );
		}
		$this->dry = (bool) WP_CLI\Utils\get_flag_value( $assoc_args, 'dry-run', false );
		$only      = WP_CLI\Utils\get_flag_value( $assoc_args, 'only', '' );
		require_once ABSPATH . 'wp-admin/includes/media.php';
		require_once ABSPATH . 'wp-admin/includes/file.php';
		require_once ABSPATH . 'wp-admin/includes/image.php';

		$langs = $this->langs();
		WP_CLI::log( 'Languages: ' . implode( ', ', $langs ) . ( function_exists( 'pll_set_post_language' ) ? ' (Polylang)' : ' (no Polylang: English only)' ) );

		if ( ! $only || 'pages' === $only || 'posts' === $only ) {
			$this->create_pages( $langs );
		}
		if ( ! $only || 'pages' === $only ) {
			$this->fill_pages( $langs );
		}
		if ( ! $only || 'options' === $only ) {
			$this->fill_options( $langs );
		}
		if ( ! $only || 'posts' === $only ) {
			$this->posts( $langs );
		}
		if ( ! $this->dry ) {
			flush_rewrite_rules();
		}
		WP_CLI::success( 'Done. Check Settings → Reading (front page = Home, posts page = Blog) and Languages → Translations.' );
	}

	private function langs() {
		if ( function_exists( 'pll_languages_list' ) ) {
			$have = (array) pll_languages_list( array( 'fields' => 'slug' ) );
			$out  = array_values( array_intersect( array( 'en', 'pt' ), $have ) );
			if ( ! in_array( 'pt', $have, true ) ) {
				WP_CLI::warning( 'Polylang has no “pt” language yet (Languages → add Português, slug pt, locale pt_PT). Portuguese skipped.' );
			}
			return $out ? $out : array( 'en' );
		}
		return array( 'en' );
	}

	/* ------------------------------------------------------------------ pages */

	private function find_page( $key, $lang ) {
		$q = array(
			'post_type'        => 'page',
			'post_status'      => array( 'publish', 'draft', 'private' ),
			'meta_key'         => '_resves_key', // phpcs:ignore WordPress.DB.SlowDBQuery
			'meta_value'       => $key, // phpcs:ignore WordPress.DB.SlowDBQuery
			'numberposts'      => 1,
			'fields'           => 'ids',
			'suppress_filters' => false,
		);
		if ( function_exists( 'pll_set_post_language' ) ) {
			$q['lang'] = $lang;
		}
		$ids = get_posts( $q );
		return $ids ? (int) $ids[0] : 0;
	}

	private function upsert_page( $key, $lang, $title, $slug, $template, $parent = 0 ) {
		$id = $this->find_page( $key, $lang );
		if ( ! $id && 'en' === $lang ) {   // adopt a page already at that address (e.g. WordPress's draft “privacy-policy”).
			$have = get_page_by_path( ( $parent > 0 ? get_post_field( 'post_name', $parent ) . '/' : '' ) . $slug, OBJECT, 'page' );
			if ( $have && ! get_post_meta( $have->ID, '_resves_key', true ) ) {
				$id = (int) $have->ID;
			}
		}
		if ( $this->dry ) {
			WP_CLI::log( sprintf( '%s page %s (%s) /%s', $id ? 'update' : 'create', $key, $lang, $slug ) );
			return $id ? $id : -1;
		}
		$post = array(
			'post_type'   => 'page',
			'post_status' => 'publish',
			'post_title'  => $title,
			'post_name'   => $slug,
			'post_parent' => $parent,
		);
		if ( $id ) {
			$post['ID'] = $id;
			wp_update_post( $post );
		} else {
			$id = wp_insert_post( $post );
		}
		update_post_meta( $id, '_resves_key', $key );
		update_post_meta( $id, '_wp_page_template', ( $template && file_exists( get_template_directory() . '/' . $template ) ) ? $template : 'default' );
		if ( function_exists( 'pll_set_post_language' ) ) {
			pll_set_post_language( $id, $lang );
		}
		$saved = get_post_field( 'post_name', $id );
		if ( $saved !== $slug ) {
			WP_CLI::warning( sprintf( '%s (%s): slug is “%s”, not “%s” — another page has it (with Polylang free, give each language its own slug or use Polylang Pro).', $key, $lang, $saved, $slug ) );
		}
		return (int) $id;
	}

	private function create_pages( $langs ) {
		foreach ( $this->data['pages'] as $key => $page ) {
			foreach ( $langs as $lang ) {
				$path   = trim( preg_replace( '#^/pt/#', '/', $page[ $lang ]['path'] ), '/' );
				$parts  = $path ? explode( '/', $path ) : array( 'home' );
				$parent = 0;
				if ( count( $parts ) > 1 ) {   // thank-you/quote → parent “thank-you” (redirects home).
					$pkey   = 'parent-' . $parts[0];
					$parent = $this->upsert_page( $pkey, $lang, ucfirst( str_replace( '-', ' ', $parts[0] ) ), $parts[0], 'templates/redirect.php' );
				}
				$slug = end( $parts );
				$this->pages[ $key ][ $lang ] = $this->upsert_page( $key, $lang, $page[ $lang ]['title'], 'home' === $key ? ( 'en' === $lang ? 'home' : 'inicio' ) : $slug, $page['template'], max( 0, $parent ) );
			}
			$this->link_translations( $this->pages[ $key ] );
		}
		// The blog page (posts index) in each language.
		foreach ( $langs as $lang ) {
			$this->pages['blog'][ $lang ] = $this->upsert_page( 'blog', $lang, 'Blog', 'blog', '' );
		}
		$this->link_translations( $this->pages['blog'] );
		if ( ! $this->dry ) {
			update_option( 'show_on_front', 'page' );
			update_option( 'page_on_front', $this->pages['home']['en'] );
			update_option( 'page_for_posts', $this->pages['blog']['en'] );
			if ( ! empty( $this->pages['privacy-policy']['en'] ) ) {
				update_option( 'wp_page_for_privacy_policy', $this->pages['privacy-policy']['en'] );
			}
		}
	}

	private function link_translations( $ids ) {
		if ( ! $this->dry && function_exists( 'pll_save_post_translations' ) && count( $ids ) > 1 ) {
			pll_save_post_translations( $ids );
		}
	}

	private function fill_pages( $langs ) {
		$keys = $this->data['keys'] ?? array();
		foreach ( $this->data['pages'] as $key => $page ) {
			$group = str_replace( '-', '_', $key );
			foreach ( $langs as $lang ) {
				$id = $this->pages[ $key ][ $lang ] ?? 0;
				if ( ! $id ) {
					continue;
				}
				$n = 0;
				foreach ( $page[ $lang ]['fields'] as $name => $value ) {
					$fk = $keys[ $group ][ $name ] ?? $name;
					if ( ! $this->dry ) {
						update_field( $fk, $this->resolve( $value, $lang ), $id );
					}
					++$n;
				}
				WP_CLI::log( sprintf( '  %s (%s): %d fields', $key, $lang, $n ) );
			}
		}
	}

	private function fill_options( $langs ) {
		$keys = $this->data['keys']['options'] ?? array();
		foreach ( $langs as $lang ) {
			$n = 0;
			foreach ( $this->data['options'][ $lang ] as $name => $value ) {
				if ( 0 === strpos( $name, '__' ) ) {
					continue;
				}
				if ( ! $this->dry ) {
					update_field( $keys[ $name ] ?? $name, $this->resolve( $value, $lang ), 'resves_' . $lang );
				}
				++$n;
			}
			WP_CLI::log( sprintf( '  Site settings (%s): %d fields', $lang, $n ) );
		}
	}

	/* ------------------------------------------------------------------ values */

	/** Seed value → ACF value: {media: path} → attachment ID, page:key#frag links → real URLs (recursive). */
	private function resolve( $v, $lang ) {
		if ( ! is_array( $v ) ) {
			return $v;
		}
		if ( array_key_exists( 'media', $v ) && 1 === count( $v ) ) {
			return $this->media_id( (string) $v['media'] );
		}
		if ( isset( $v['url'] ) && is_string( $v['url'] ) && 0 === strpos( $v['url'], 'page:' ) ) {
			$ref      = substr( $v['url'], 5 );
			$frag     = '';
			if ( false !== strpos( $ref, '#' ) ) {
				list( $ref, $frag ) = explode( '#', $ref, 2 );
				$frag = '#' . $frag;
			}
			$id       = $this->pages[ $ref ][ $lang ] ?? 0;
			$v['url'] = ( $id > 0 ? get_permalink( $id ) : resves_url( $ref, $lang ) ) . $frag;
			return $v;
		}
		foreach ( $v as $k => $x ) {
			$v[ $k ] = $this->resolve( $x, $lang );
		}
		return $v;
	}

	/** Import a theme file (static/…) into the Media Library once; the largest size of a photo is used. */
	private function media_id( $path ) {
		$path = preg_replace( '/\?.*$/', '', $path );
		$dir  = get_template_directory() . '/static';
		$best = $path;
		if ( preg_match( '#^(.*)-(\d{3,4})(\.\w+)$#', $path, $m ) ) {
			foreach ( array( 2400, 1600, 1400, 1200, 800, 400 ) as $w ) {
				if ( file_exists( $dir . $m[1] . '-' . $w . $m[3] ) ) {
					$best = $m[1] . '-' . $w . $m[3];
					break;
				}
			}
		}
		if ( isset( $this->media[ $best ] ) ) {
			return $this->media[ $best ];
		}
		$found = get_posts(
			array(
				'post_type'   => 'attachment',
				'post_status' => 'inherit',
				'meta_key'    => '_resves_source', // phpcs:ignore WordPress.DB.SlowDBQuery
				'meta_value'  => $best, // phpcs:ignore WordPress.DB.SlowDBQuery
				'numberposts' => 1,
				'fields'      => 'ids',
				'lang'        => '',
			)
		);
		if ( $found ) {
			return $this->media[ $best ] = (int) $found[0];
		}
		if ( preg_match( '/\.svg$/i', $best ) ) {
			return 0;   // WordPress does not take SVG uploads: the template falls back to the theme file.
		}
		if ( $this->dry || ! file_exists( $dir . $best ) ) {
			if ( ! $this->dry ) {
				WP_CLI::warning( 'Missing theme file ' . $best );
			}
			return 0;
		}
		$tmp = wp_tempnam( basename( $best ) );
		copy( $dir . $best, $tmp );
		$name = preg_replace( '/-(\d{3,4})(\.\w+)$/', '$2', basename( $best ) );
		$id   = media_handle_sideload( array( 'name' => $name, 'tmp_name' => $tmp ), 0 );
		if ( is_wp_error( $id ) ) {
			WP_CLI::warning( $best . ': ' . $id->get_error_message() );
			return 0;
		}
		update_post_meta( $id, '_resves_source', $best );
		WP_CLI::log( '  media ' . $best . ' → #' . $id );
		return $this->media[ $best ] = (int) $id;
	}

	/* ------------------------------------------------------------------ blog */

	private function posts( $langs ) {
		foreach ( $this->data['posts'] ?? array() as $key => $post ) {
			$ids = array();
			foreach ( $langs as $lang ) {
				if ( empty( $post[ $lang ] ) ) {
					continue;
				}
				$p     = $post[ $lang ];
				$q     = array(
					'post_type'   => 'post',
					'post_status' => array( 'publish', 'draft' ),
					'meta_key'    => '_resves_key', // phpcs:ignore WordPress.DB.SlowDBQuery
					'meta_value'  => $key, // phpcs:ignore WordPress.DB.SlowDBQuery
					'numberposts' => 1,
					'fields'      => 'ids',
				);
				if ( function_exists( 'pll_set_post_language' ) ) {
					$q['lang'] = $lang;
				}
				$found = get_posts( $q );
				if ( $this->dry ) {
					WP_CLI::log( sprintf( '%s post %s (%s)', $found ? 'update' : 'create', $p['slug'], $lang ) );
					continue;
				}
				$cat = $this->category( $p['category'], $p['category_slug'], $lang );
				// pictures in the story text point at the theme files (static/img/…).
				$p['content'] = preg_replace_callback(
					'#(?<=["\s,])/img/#',
					function () {
						return get_template_directory_uri() . '/static/img/';
					},
					$p['content']
				);
				$arr = array(
					'post_type'     => 'post',
					'post_status'   => 'publish',
					'post_title'    => $p['title'],
					'post_name'     => $p['slug'],
					'post_excerpt'  => $p['excerpt'],
					'post_content'  => $p['content'],
					'post_date'     => $p['date'],
					'post_category' => $cat ? array( $cat ) : array(),
				);
				if ( $found ) {
					$arr['ID'] = (int) $found[0];
				}
				$id = $found ? wp_update_post( $arr ) : wp_insert_post( $arr );
				update_post_meta( $id, '_resves_key', $key );
				if ( function_exists( 'pll_set_post_language' ) ) {
					pll_set_post_language( $id, $lang );
				}
				$img = $this->media_id( $p['image'] );
				if ( $img ) {
					set_post_thumbnail( $id, $img );
				}
				foreach ( array( 'read_time', 'sample', 'cover_alt' ) as $f ) {
					if ( isset( $p[ $f ] ) ) {
						update_field( $f, $p[ $f ], $id );
					}
				}
				$ids[ $lang ] = $id;
				WP_CLI::log( sprintf( '  post %s (%s) #%d', $p['slug'], $lang, $id ) );
			}
			$this->link_translations( $ids );
		}
	}

	private function category( $name, $slug, $lang ) {
		$slug = 'en' === $lang ? $slug : $slug . '-' . $lang;
		$t    = get_term_by( 'slug', $slug, 'category' );
		if ( ! $t ) {
			$r = wp_insert_term( $name, 'category', array( 'slug' => $slug ) );
			if ( is_wp_error( $r ) ) {
				return 0;
			}
			$t = get_term( $r['term_id'], 'category' );
		}
		if ( function_exists( 'pll_set_term_language' ) ) {
			pll_set_term_language( $t->term_id, $lang );
		}
		return (int) $t->term_id;
	}
}

WP_CLI::add_command( 'resves seed', 'Resves_Seed_Command' );
