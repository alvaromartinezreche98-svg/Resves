<?php
/**
 * One story (single.php): header, text, a visit invitation, more stories.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

the_post();
$resves_post = get_post();
list( $resves_topic ) = resves_post_topic( $resves_post );
$resves_cover = get_post_thumbnail_id();
$resves_alt   = function_exists( 'get_field' ) ? (string) get_field( 'cover_alt' ) : '';
?>
<main class="bp" id="main">
	<header class="bp__hero" data-tone="paper">
		<p class="bp__crumb"><a href="<?php echo esc_url( resves_url( 'blog' ) ); ?>"><?php echo esc_html( resves_t( 'All stories' ) ); ?></a></p>
		<p class="bl__meta"><span class="bl__cat"><?php echo esc_html( $resves_topic ); ?></span><span><?php echo RESVES_ICON_CAL . esc_html( resves_post_month() ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span><span><?php echo RESVES_ICON_CLOCK . esc_html( resves_read_time() ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span><?php if ( resves_post_is_sample( $resves_post ) ) : ?><span class="bl__sample"><?php echo esc_html( resves_t( 'Sample post' ) ); ?></span><?php endif; ?></p>
		<?php $resves_h1 = resves_split_words( esc_html( get_the_title() ), 'mw' ); ?>
		<h1 class="bp__h1"<?php echo false !== strpos( $resves_h1, 'mw__i' ) ? ' data-m-words' : ''; ?> data-hr="0"><?php echo $resves_h1; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped title. ?></h1>
		<p class="bp__dek"><?php echo esc_html( get_the_excerpt() ); ?></p>
		<?php if ( $resves_cover ) : ?>
		<figure data-m="image" class="bp__cover"><?php echo wp_get_attachment_image( $resves_cover, 'full', false, array( 'sizes' => '(min-width: 1200px) 72rem, 100vw', 'alt' => $resves_alt ? $resves_alt : get_post_meta( $resves_cover, '_wp_attachment_image_alt', true ), 'decoding' => 'async', 'loading' => false ) ); ?></figure>
		<?php endif; ?>
	</header>
	<article class="bp__text" data-tone="paper">
		<?php the_content(); ?>
		<aside class="bp__cta">
			<div><p class="bp__cta-t"><?php echo esc_html( resves_t( 'Come and see it for yourself' ) ); ?></p><p class="bp__cta-l"><?php echo esc_html( resves_t( 'Visits Monday to Friday, 10:00–17:00. We’ll show you around.' ) ); ?></p></div>
			<a class="btn btn--primary" href="<?php echo esc_url( resves_url( 'contact' ) ); ?>" data-open-dialog="visit" data-plan="not-sure"><span class="btn__t"><?php echo esc_html( resves_t( 'Book a visit' ) ); ?></span><?php echo RESVES_ICON_ARROW; // phpcs:ignore WordPress.Security.EscapeOutput ?></a>
		</aside>
	</article>
	<?php
	$resves_more = get_posts(
		array(
			'post_type'        => 'post',
			'numberposts'      => 2,
			'post__not_in'     => array( get_the_ID() ),
			'suppress_filters' => false,
		)
	);
	if ( $resves_more ) :
		?>
	<section data-m="stagger" class="bl__grid bl__grid--more" data-tone="paper" aria-labelledby="bp-more">
		<h2 id="bp-more" class="bl__more-h" data-hr="0"><?php echo esc_html( resves_t( 'More stories' ) ); ?></h2>
		<?php
		foreach ( $resves_more as $resves_i => $resves_p ) {
			resves_blog_card( $resves_p, $resves_i );
		}
		?>
	</section>
	<?php endif; ?>
</main>
