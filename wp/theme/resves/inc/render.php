<?php
/**
 * Resvés — output helpers used by the template parts.
 *
 * Every function here has a Python twin in tools/wp/engine.py (render_*), which proves the templates against the
 * finished static site. Change one, change the other.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

/* -------------------------------------------------------------------------- fields */

/** All ACF fields of the page being shown (cached). */
function resves_fields( $post_id = null ) {
	static $cache = array();
	$post_id = $post_id ? $post_id : get_queried_object_id();
	if ( ! isset( $cache[ $post_id ] ) ) {
		$cache[ $post_id ] = function_exists( 'get_fields' ) ? (array) get_fields( $post_id ) : array();
	}
	return $cache[ $post_id ];
}

/** Rows of an ACF repeater (ACF gives false or '' when there are none). */
function resves_rows( $v ) {
	return is_array( $v ) ? array_values( array_filter( $v, 'is_array' ) ) : array();
}

/* -------------------------------------------------------------------------- text */

/** Plain text of a marked-up title: *hl* _aside_ | → words. */
function resves_plain( $v ) {
	if ( is_array( $v ) ) {
		$v = $v['title'] ?? '';
	}
	return trim( preg_replace( '/\s+/u', ' ', preg_replace( '/[*_|]/', ' ', (string) $v ) ) );
}

/** Link title or plain value (Tpl {field}). */
function resves_plain_link( $v ) {
	return is_array( $v ) ? (string) ( $v['title'] ?? '' ) : (string) $v;
}

/** “Basak Feyzioglu” → “BF”. */
function resves_initials( $v ) {
	$words = preg_split( '/\s+/u', resves_plain( $v ), -1, PREG_SPLIT_NO_EMPTY );
	$out   = '';
	foreach ( array_slice( $words, 0, 2 ) as $w ) {
		$out .= mb_substr( $w, 0, 1 );
	}
	return mb_strtoupper( $out );
}

/** Tags allowed in the small rich-text fields (answers, leads, prices). */
function resves_inline_tags() {
	$a = array(
		'class'       => true,
		'title'       => true,
		'href'        => true,
		'target'      => true,
		'rel'         => true,
		'aria-hidden' => true,
		'data-open-dialog' => true,
		'data-plan'   => true,
		'lang'        => true,
	);
	return array(
		'b'      => $a,
		'strong' => $a,
		'em'     => $a,
		'i'      => $a,
		'br'     => $a,
		'small'  => $a,
		'span'   => $a,
		'mark'   => $a,
		'a'      => $a,
		'p'      => $a,
		'svg'    => array( 'class' => true, 'aria-hidden' => true, 'viewbox' => true, 'focusable' => true, 'fill' => true, 'stroke' => true ),
		'use'    => array( 'href' => true ),
		'path'   => array( 'd' => true ),
	);
}

/**
 * Title markup → HTML. *words* = highlight, _words_ = small aside, | = next line.
 * $o: hl (class), hl_tag, lines (wrappers with {}), sep, words (mw | w | sw | lt), em_last.
 */
function resves_marked( $value, $o = array() ) {
	$o     = wp_parse_args( $o, array( 'hl' => 'tw-hl', 'hl_tag' => 'span', 'lines' => array( '{}' ), 'sep' => ' ', 'words' => '', 'em_last' => false ) );
	$lines = explode( '|', (string) $value );
	$out   = array();
	$last  = count( $lines ) - 1;
	foreach ( $lines as $k => $line ) {
		$h = esc_html( trim( $line ) );
		$h = preg_replace( '/\*(.+?)\*/u', '<' . $o['hl_tag'] . ' class="' . esc_attr( $o['hl'] ) . '">$1</' . $o['hl_tag'] . '>', $h );
		$h = preg_replace( '/(?<![\w])_(.+?)_(?![\w])/u', '<small class="heading-aside">$1</small>', $h );
		if ( $o['em_last'] && $k === $last ) {
			$h = preg_replace( '#(<small class="heading-aside">[^<]*</small> <' . $o['hl_tag'] . ' class="' . preg_quote( $o['hl'], '#' ) . '">[^<]*</' . $o['hl_tag'] . '>)$#u', '<em>$1</em>', $h );
		}
		$t     = $o['lines'][ $k ] ?? end( $o['lines'] );
		$out[] = str_replace( '{}', $h, $t );
	}
	return resves_split_words( implode( $o['sep'], $out ), $o['words'] );
}

/** Python twin: word_delay() — eased delay per word, capped. */
function resves_word_delay( $i ) {
	return (int) min( 620, round( 58 * pow( $i, 0.82 ) ) );
}

/**
 * Wrap every text word of an HTML string for the entrance motion (motion.py split_heading and friends).
 * mw: <span class="mw [mw--acc]"><span class="mw__i" style="--wd:Nms">w</span></span>
 * w: <span class="w" style="--w:i">  sw: <span class="sw" style="--wi:i">  lt: one span.lt per letter (--i).
 */
function resves_split_words( $html, $mode, $start = 0 ) {
	if ( ! $mode ) {
		return $html;
	}
	if ( 'mw' === $mode && 0 === (int) $start ) {
		$out = resves_split_words_run( $html, $mode, 0 );
		return substr_count( $out, 'class="mw__i"' ) >= 2 ? $out : $html; // one word: the block reveal is enough.
	}
	return resves_split_words_run( $html, $mode, $start );
}

/** The word wrapping itself (see resves_split_words). */
function resves_split_words_run( $html, $mode, $start = 0 ) {
	$void  = array( 'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr' );
	$parts = preg_split( '/(<[^>]+>)/', $html, -1, PREG_SPLIT_DELIM_CAPTURE | PREG_SPLIT_NO_EMPTY );
	$out   = '';
	$stack = array();
	$i     = (int) $start;
	foreach ( $parts as $part ) {
		if ( '<' === $part[0] ) {
			preg_match( '#</?\s*([a-zA-Z0-9]+)#', $part, $m );
			$name = strtolower( $m[1] ?? '' );
			if ( 0 === strpos( $part, '</' ) ) {
				array_pop( $stack );
			} elseif ( '/>' !== substr( $part, -2 ) && ! in_array( $name, $void, true ) ) {
				$stack[] = array(
					(bool) preg_match( '/class="[^"]*\b(tw-hl|uh__mark|mk)\b/', $part ) || in_array( $name, array( 'em', 'mark' ), true ),
					false !== strpos( $part, 'visually-hidden' ) || in_array( $name, array( 'svg', 'script' ), true ),
				);
			}
			$out .= $part;
			continue;
		}
		$skip = false;
		$acc  = false;
		foreach ( $stack as $s ) {
			$acc  = $acc || $s[0];
			$skip = $skip || $s[1];
		}
		if ( $skip ) {
			$out .= $part;
			continue;
		}
		foreach ( preg_split( '/(*UCP)(\s+)/u', $part, -1, PREG_SPLIT_DELIM_CAPTURE | PREG_SPLIT_NO_EMPTY ) as $w ) {
			if ( preg_match( '/^\s+$/u', $w ) ) {
				$out .= $w;
				continue;
			}
			if ( 'mw' === $mode ) {
				$out .= '<span class="' . ( $acc ? 'mw mw--acc' : 'mw' ) . '"><span class="mw__i" style="--wd:' . resves_word_delay( $i ) . 'ms">' . $w . '</span></span>';
			} elseif ( 'w' === $mode ) {
				$out .= '<span class="w" style="--w:' . $i . '">' . $w . '</span>';
			} elseif ( 'sw' === $mode ) {
				$out .= '<span class="sw" style="--wi:' . $i . '">' . $w . '</span>';
			} elseif ( 'lt' === $mode ) {
				foreach ( preg_split( '//u', html_entity_decode( $w, ENT_QUOTES, 'UTF-8' ), -1, PREG_SPLIT_NO_EMPTY ) as $ch ) {
					$out .= '<span class="lt" style="--i:' . $i . '">' . esc_html( $ch ) . '</span>';
					++$i;
				}
				continue;
			}
			++$i;
		}
	}
	return $out;
}

/* -------------------------------------------------------------------------- media */

/** Theme asset URL for a root path of the static build (/img/…, /fonts/…, /assets/…). */
function resves_asset( $path ) {
	return get_template_directory_uri() . '/static' . $path;
}

/** srcset with root paths → theme URLs. */
function resves_srcset( $srcset ) {
	return preg_replace_callback( '#(^|,\s*)(/[^\s,]+)#', function ( $m ) {
		return $m[1] . resves_asset( $m[2] );
	}, $srcset );
}

/** url(/img/…) inside a style attribute → theme URLs. */
function resves_style_urls( $style ) {
	return preg_replace_callback( '#url\((/[^)]+)\)#', function ( $m ) {
		return 'url(' . resves_asset( $m[1] ) . ')';
	}, $style );
}

/** Attachment ID from an ACF image/file value (array, ID or URL). */
function resves_media_id( $v ) {
	if ( is_array( $v ) ) {
		return (int) ( $v['ID'] ?? $v['id'] ?? 0 );
	}
	if ( is_numeric( $v ) ) {
		return (int) $v;
	}
	return $v ? (int) attachment_url_to_postid( $v ) : 0;
}

/** WordPress image size closest to the width the design asked for. */
function resves_size_for( $width ) {
	$width = (int) $width;
	if ( $width && $width <= 400 ) {
		return 'medium';
	}
	if ( $width && $width <= 800 ) {
		return 'medium_large';
	}
	if ( $width && $width <= 1600 ) {
		return '1536x1536';
	}
	return 'full';
}

/**
 * One attribute of an <img> for an ACF image: src, srcset, data-src, data-srcset, width, height.
 * $orig is the value in the design; with no image chosen the design's own file is used.
 */
function resves_img_attr( $img, $part, $orig ) {
	$id = resves_media_id( $img );
	if ( ! $id ) {
		$first = preg_replace( '/[\s,].*$/s', '', trim( (string) $orig ) );
		if ( ! in_array( $part, array( 'width', 'height' ), true ) && ( '' === $first || ! file_exists( get_template_directory() . '/static' . $first ) ) ) {
			return '';
		}
		if ( in_array( $part, array( 'srcset', 'data-srcset' ), true ) ) {
			return resves_srcset( $orig );
		}
		return in_array( $part, array( 'width', 'height' ), true ) ? $orig : resves_asset( $orig );
	}
	static $want = array();
	$key = $id . '|' . $part;
	if ( in_array( $part, array( 'src', 'data-src' ), true ) ) {
		preg_match( '/-(\d{3,4})\.\w+$/', (string) $orig, $m );
		$size        = resves_size_for( $m[1] ?? 0 );
		$want[ $id ] = $size;
		return (string) wp_get_attachment_image_url( $id, $size );
	}
	if ( in_array( $part, array( 'srcset', 'data-srcset' ), true ) ) {
		return (string) wp_get_attachment_image_srcset( $id, 'full' );
	}
	$src = wp_get_attachment_image_src( $id, $want[ $id ] ?? 'full' );
	if ( ! $src ) {
		return $orig;
	}
	return (string) ( 'width' === $part ? $src[1] : $src[2] );
}

/** Alt text: the page's own (per language) first, then the media library's. */
function resves_img_alt( $img, $alt ) {
	if ( '' !== (string) $alt ) {
		return $alt;
	}
	$id = resves_media_id( $img );
	return $id ? (string) get_post_meta( $id, '_wp_attachment_image_alt', true ) : '';
}

/** URL of an ACF file/image value; the design path when it is a theme file. */
function resves_file_url( $v ) {
	if ( is_array( $v ) ) {
		return (string) ( $v['url'] ?? '' );
	}
	if ( is_numeric( $v ) ) {
		return (string) wp_get_attachment_url( (int) $v );
	}
	$v = (string) $v;
	return ( '' !== $v && '/' === $v[0] && '/' !== ( $v[1] ?? '' ) ) ? resves_asset( $v ) : $v;
}

/** ACF link field part: url | title | target. */
function resves_link( $link, $part ) {
	if ( ! is_array( $link ) ) {
		return 'url' === $part ? (string) $link : '';
	}
	return (string) ( $link[ $part ] ?? '' );
}

/** Icon markup (inner SVG of the wrapper) from the theme's icon library. */
function resves_icon( $key ) {
	static $icons = null;
	if ( null === $icons ) {
		$icons = include get_template_directory() . '/inc/icons.php';
	}
	return $icons[ (string) $key ] ?? '';
}

/* -------------------------------------------------------------------------- components */

/** Hero film: clips (the first loads at once, the rest on demand). Twin: spec_shared.HeroSlides.render(). */
function resves_hero_slides( $slides ) {
	$out = array();
	foreach ( array_values( resves_rows( $slides ) ) as $i => $s ) {
		$v     = resves_file_url( $s['video'] ?? '' );
		$sm    = resves_file_url( $s['video_small'] ?? '' );
		$sm    = $sm ? $sm : $v;
		$p     = resves_file_url( $s['poster'] ?? '' );
		$d     = esc_attr( $s['duration'] ?? 4 );
		$len   = esc_attr( $s['length'] ?? 3.5 );
		$rate  = esc_attr( $s['rate'] ?? 0.85 );
		if ( 0 === $i ) {
			$out[] = '<div class="hs hs--video is-on" data-hs data-duration="' . $d . '"><video autoplay data-rate="' . $rate . '" data-len="' . $len . '" data-start="0" muted playsinline preload="auto" aria-hidden="true" tabindex="-1" poster="' . esc_url( $p ) . '" data-src-mp4="' . esc_url( $v ) . '" data-src-sm="' . esc_url( $sm ) . '"><source src="' . esc_url( $sm ) . '" type="video/mp4" media="(max-width: 759px)"><source src="' . esc_url( $v ) . '" type="video/mp4"></video></div>';
		} else {
			$out[] = '<div class="hs hs--video" data-hs data-duration="' . $d . '"><video data-rate="' . $rate . '" data-len="' . $len . '" data-start="0" muted playsinline preload="none" aria-hidden="true" tabindex="-1" data-poster="' . esc_url( $p ) . '" data-src-mp4="' . esc_url( $v ) . '" data-src-sm="' . esc_url( $sm ) . '"></video></div>';
		}
	}
	echo implode( "\n", $out ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- escaped above.
}

/** One progress bar per hero clip. */
function resves_hero_bars( $slides ) {
	echo str_repeat( '<i data-hs-bar><b></b></i>', count( resves_rows( $slides ) ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
}

/** Memberships plan cards (Site settings → plans). Twin of spec_membership.PlanCards.render. */
function resves_plan_cards( $plans ) {
	$arrow = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>';
	$cards = array();
	foreach ( array_values( resves_rows( $plans ) ) as $i => $p ) {
		$img   = $p['image'] ?? array();
		$price = ! empty( $p['unit'] )
			? '<span>' . esc_html( $p['price_label'] ?? '' ) . '</span> <b>' . esc_html( $p['price'] ?? '' ) . '</b> <span>' . esc_html( $p['unit'] ) . '</span>'
			: '<b>' . esc_html( $p['price'] ?? '' ) . '</b>';
		$extra = '';
		if ( ! empty( $p['cta_dialog_plan'] ) ) {
			$extra = ' data-open-dialog="visit" data-plan="' . esc_attr( $p['cta_dialog_plan'] ) . '"';
		} elseif ( ! empty( $p['cta_product'] ) ) {
			$extra = ' data-product="' . esc_attr( $p['cta_product'] ) . '" rel="noopener"';
		}
		$rows = '';
		if ( ! empty( $p['rows'] ) ) {
			foreach ( resves_rows( $p['rows'] ) as $r ) {
				$rows .= '<li><span>' . esc_html( $r['label'] ?? '' ) . '</span><b>' . esc_html( $r['price'] ?? '' ) . '</b></li>';
			}
			$rows = '<ul class="pk__rows">' . $rows . '</ul>';
		}
		$chips = '';
		foreach ( resves_rows( $p['chips'] ?? array() ) as $c ) {
			$chips .= '<li>' . wp_kses( $c['tag'] ?? '', resves_inline_tags() ) . '</li>';
		}
		$featured = ! empty( $p['featured'] );
		$cards[]  = '<article class="pk__card' . ( $featured ? ' pk__card--featured' : '' ) . '" id="' . esc_attr( $p['anchor'] ?? '' ) . '" style="--k:' . (int) $i . '" data-pk-card data-line="' . esc_attr( $p['line'] ?? '' ) . '" data-text="' . esc_attr( $p['text'] ?? '' ) . '">'
			. ( ! empty( $p['extra_anchor'] ) ? '<span id="' . esc_attr( $p['extra_anchor'] ) . '" class="mb__anchor" aria-hidden="true"></span>' : '' )
			. '<div class="pk__top"><div><h3 class="pk__name">' . esc_html( $p['name'] ?? '' ) . '</h3><ul class="pk__chips">' . $chips . '</ul></div><span class="pk__go" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span></div>'
			. '<p class="pk__line">' . esc_html( $p['line'] ?? '' ) . '</p><p class="pk__text">' . esc_html( $p['text'] ?? '' ) . '</p>'
			. '<figure class="pk__pic" aria-hidden="true"><img class="pk__img" src="' . esc_attr( resves_img_attr( $img, 'src', '' ) ) . '" srcset="' . esc_attr( resves_img_attr( $img, 'srcset', '' ) ) . '" sizes="(min-width: 1024px) 46vw, 100vw" width="' . esc_attr( resves_img_attr( $img, 'width', '1600' ) ) . '" height="' . esc_attr( resves_img_attr( $img, 'height', '1067' ) ) . '" alt="" loading="lazy" decoding="async"><span class="pk__num">' . sprintf( '%02d', $i + 1 ) . '</span></figure>'
			. '<div class="pk__foot"><div class="pk__buy"><p class="pk__price">' . $price . '</p><a class="btn btn--' . ( $featured ? 'primary' : 'outline' ) . '" href="' . esc_url( resves_link( $p['cta'] ?? array(), 'url' ) ) . '"' . $extra . '><span class="btn__t">' . esc_html( resves_link( $p['cta'] ?? array(), 'title' ) ) . '</span>' . $arrow . '</a></div>' . $rows
			. ( ! empty( $p['note'] ) ? '<p class="pk__note">' . esc_html( $p['note'] ) . '</p>' : '' ) . '</div></article>';
	}
	echo implode( "\n", $cards ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
}

/** Memberships other solutions (Site settings → other_solutions). Twin of spec_membership.OtherSolutions.render. */
function resves_other_solutions( $items ) {
	$arrow = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>';
	$out   = array();
	foreach ( array_values( resves_rows( $items ) ) as $i => $s ) {
		$out[] = '<article class="osx__card" id="' . esc_attr( $s['anchor'] ?? '' ) . '" style="--k:' . (int) $i . '">' . "\n"
			. '<span class="osx__arrow" aria-hidden="true">' . resves_icon( $s['icon'] ?? '' ) . '</span>' . "\n"
			. '<div class="osx__body"><h3 class="osx__name">' . esc_html( $s['name'] ?? '' ) . '</h3>' . "\n"
			. '<div data-m="text" class="osx__more"><div class="osx__in"><p class="osx__text">' . esc_html( $s['text'] ?? '' ) . '</p>' . "\n"
			. '<div class="osx__foot"><p class="osx__price"><b>' . esc_html( $s['price'] ?? '' ) . '</b>'
			. ( ! empty( $s['unit'] ) ? ' <span>' . esc_html( $s['unit'] ) . '</span>' : '' )
			. ( ! empty( $s['note'] ) ? '<small>' . esc_html( $s['note'] ) . '</small>' : '' ) . '</p>' . "\n"
			. '<a class="btn btn--outline" href="' . esc_url( resves_link( $s['cta'] ?? array(), 'url' ) ) . '"><span class="btn__t">' . esc_html( resves_link( $s['cta'] ?? array(), 'title' ) ) . '</span>' . $arrow . '</a></div></div></div></div>' . "\n</article>";
	}
	echo implode( "\n", $out ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
}


/** Words wrapped for the masked word reveal (plain text in). Twin: spec_about. */
function resves_mw( $text, $start = 0 ) {
	$out = array();
	foreach ( preg_split( '/(*UCP)\s+/u', trim( (string) $text ), -1, PREG_SPLIT_NO_EMPTY ) as $k => $w ) {
		$out[] = '<span class="mw"><span class="mw__i" style="--wd:' . resves_word_delay( $start + $k ) . 'ms">' . esc_html( $w ) . '</span></span>';
	}
	return implode( ' ', $out );
}

/** Letters, each in its own word mask (big words split letter by letter). Twin: spec_about. */
function resves_lt_mw( $text, $start = 0 ) {
	$out = '';
	foreach ( mb_str_split( (string) $text ) as $k => $ch ) {
		$out .= '<span class="lt" style="--i:' . $k . '"><span class="mw"><span class="mw__i" style="--wd:' . resves_word_delay( $start + $k ) . 'ms">' . esc_html( $ch ) . '</span></span></span>';
	}
	return $out;
}

/** Homepage membership cards (page field “plans”). Twin of spec_home.PlanCards.render. */
function resves_home_plan_cards( $plans ) {
	$arrow = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>';
	foreach ( array_values( resves_rows( $plans ) ) as $i => $p ) {
		$featured = ! empty( $p['featured'] );
		echo '<li class="mb__slot" data-mb-slot><article data-m="text" data-m-k="' . (int) $i . '" class="mb__card' . ( $featured ? ' mb__card--featured' : '' ) . '">'; // phpcs:ignore WordPress.Security.EscapeOutput
		echo '<h3 class="mb__name">' . esc_html( $p['name'] ?? '' ) . '</h3><p class="mb__line">' . esc_html( $p['line'] ?? '' ) . '</p><p class="mb__text">' . esc_html( $p['text'] ?? '' ) . '</p>';
		echo '<p class="mb__note">' . resves_icon( $p['note_icon'] ?? '' ) . '<span>' . esc_html( $p['note'] ?? '' ) . '</span></p>'; // phpcs:ignore WordPress.Security.EscapeOutput -- theme icon library.
		if ( ! empty( $p['rows'] ) ) {
			echo '<ul class="mb__rows">';
			foreach ( resves_rows( $p['rows'] ) as $r ) {
				echo '<li><span>' . esc_html( $r['label'] ?? '' ) . '</span><b>' . esc_html( $r['price'] ?? '' ) . '</b></li>';
			}
			echo '</ul>';
		}
		if ( ! empty( $p['see'] ) ) {
			echo '<a class="link mb__see" href="' . esc_url( resves_link( $p['see'], 'url' ) ) . '"><span class="btn__t">' . esc_html( resves_link( $p['see'], 'title' ) ) . '</span>' . $arrow . '</a>'; // phpcs:ignore WordPress.Security.EscapeOutput
		}
		$price = ( ! empty( $p['price_label'] ) ? '<span>' . esc_html( $p['price_label'] ) . '</span> ' : '' ) . '<b>' . esc_html( $p['price'] ?? '' ) . '</b>' . ( ! empty( $p['unit'] ) ? ' <span>' . esc_html( $p['unit'] ) . '</span>' : '' );
		$cta   = $p['cta'] ?? array();
		$act   = (string) ( $p['cta_action'] ?? '' );
		$ref   = (string) ( $p['cta_ref'] ?? '' );
		$attrs = ' href="' . esc_url( resves_link( $cta, 'url' ) ) . '"';
		if ( '' !== $act ) {
			$attrs .= ' data-open-dialog="' . esc_attr( $act ) . '"';
			if ( 'visit' === $act && '' !== $ref ) {
				$attrs .= ' data-plan="' . esc_attr( $ref ) . '"';
			}
		} elseif ( '' !== $ref ) {
			$attrs .= ' data-product="' . esc_attr( $ref ) . '" rel="noopener"';
		}
		echo '<div class="mb__foot"><p class="mb__price">' . $price . '</p><a class="btn ' . ( $featured ? 'btn--primary' : 'btn--outline' ) . '"' . $attrs . '><span class="btn__t">' . esc_html( resves_link( $cta, 'title' ) ) . '</span>' . $arrow . '</a></div>'; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
		echo '</article></li>';
	}
}
