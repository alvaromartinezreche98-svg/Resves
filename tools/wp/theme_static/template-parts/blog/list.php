<?php
/**
 * Blog index: topic chips + story cards (the posts page, home.php).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

$resves_posts = get_posts(
	array(
		'post_type'        => 'post',
		'numberposts'      => 60,
		'suppress_filters' => false,
	)
);
?>
<section data-m="stagger" class="bl__list" data-tone="linen" aria-labelledby="bl-all">
	<div class="bl__bar">
		<h2 id="bl-all" class="bl__bar-h" data-hr="0"><?php echo esc_html( resves_t( 'All stories' ) ); ?></h2>
		<div class="bl__chips" role="group" aria-label="<?php echo esc_attr( resves_t( 'Filter by topic' ) ); ?>"><?php resves_blog_chips( $resves_posts ); ?></div>
	</div>
	<div class="bl__grid">
	<?php
	foreach ( $resves_posts as $resves_i => $resves_post ) {
		resves_blog_card( $resves_post, $resves_i, 0 === $resves_i );
	}
	?>
	</div>
	<p class="bl__none" hidden><?php echo esc_html( resves_t( 'No stories in this topic yet.' ) ); ?></p>
</section>
