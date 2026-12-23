<?php
defined( 'ABSPATH' ) || exit;

add_action( 'wp_enqueue_scripts', function () {
    wp_enqueue_style(
        'pensioner-kallyan-fonts',
        'https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400;500;600;700;800&family=Noto+Serif+Bengali:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap',
        array(),
        null
    );
    wp_enqueue_style(
        'pensioner-kallyan',
        get_stylesheet_uri(),
        array( 'pensioner-kallyan-fonts' ),
        wp_get_theme()->get( 'Version' )
    );
    wp_enqueue_script(
        'pensioner-kallyan-site',
        get_theme_file_uri( 'assets/site.js' ),
        array(),
        wp_get_theme()->get( 'Version' ),
        true
    );
    wp_add_inline_script(
        'pensioner-kallyan-site',
        'window.pksSiteConfig = ' . wp_json_encode( array(
            'searchIndexUrl' => get_theme_file_uri( 'assets/search-index.json' ),
            'logoBnUrl'      => get_theme_file_uri( 'assets/logo-bn.png' ),
            'logoEnUrl'      => get_theme_file_uri( 'assets/logo.png' ),
            'defaultLang'    => 'bn',
        ) ) . ';',
        'before'
    );
} );

add_action( 'after_setup_theme', function () {
    add_editor_style( 'style.css' );
    register_block_pattern_category(
        'pks-sections',
        array( 'label' => __( 'Pensioner Kallyan Sections', 'pensioner-kallyan' ) )
    );
    if ( function_exists( 'register_block_pattern' ) ) {
        register_block_pattern(
            'pensioner-kallyan/profile-share-bar',
            array(
                'title'       => 'প্রোফাইল শেয়ার বাটন বার',
                'description' => 'একক প্রোফাইল বা যেকোনো পেজে হোয়াটসঅ্যাপ, ফেসবুক ও লিংক কপি শেয়ার বাটন যুক্ত করে।',
                'categories'  => array( 'pks-sections' ),
                'content'     => '<!-- wp:shortcode -->[pks_profile_share]<!-- /wp:shortcode -->',
            )
        );
    }
} );

// We output our own absolute canonical below; drop core's to avoid duplicates.
remove_action( 'wp_head', 'rel_canonical' );

add_action( 'wp_head', function () {
    $title   = wp_get_document_title();
    $desc    = get_bloginfo( 'description' ) ?: 'Pensioners Welfare Association, Bangladesh';
    $og_img  = get_theme_file_uri( 'assets/og-logo.jpg' );
    $og_type = 'website';
    $fav_png = get_theme_file_uri( 'assets/favicon.png' );
    $fav_ico = get_theme_file_uri( 'assets/favicon.ico' );
    $apple   = get_theme_file_uri( 'assets/apple-touch-icon.png' );
    $og_img_w = 1200;
    $og_img_h = 630;
    if ( is_singular( 'pks_profile' ) ) {
        $pid     = get_queried_object_id();
        $og_type = 'profile';
        $excerpt = $pid ? trim( wp_strip_all_tags( get_the_excerpt( $pid ) ) ) : '';
        $mno     = $pid ? trim( (string) get_post_meta( $pid, '_pks_member_no', true ) ) : '';
        if ( $excerpt || $mno ) {
            $desc = trim( $excerpt . ( $mno ? ( $excerpt ? ' · ' : '' ) . 'সদস্য নং: ' . $mno : '' ) );
        }
        $thumb = $pid ? wp_get_attachment_image_src( get_post_thumbnail_id( $pid ), 'large' ) : false;
        if ( $thumb ) {
            $og_img   = $thumb[0];
            $og_img_w = (int) $thumb[1];
            $og_img_h = (int) $thumb[2];
        }
    }
    echo '<link rel="icon" type="image/x-icon" href="' . esc_url( $fav_ico ) . '" />' . "\n";
    echo '<link rel="icon" type="image/png" sizes="64x64" href="' . esc_url( $fav_png ) . '" />' . "\n";
    echo '<link rel="apple-touch-icon" sizes="180x180" href="' . esc_url( $apple ) . '" />' . "\n";
    global $wp;
    $canonical = is_singular() ? get_permalink() : home_url( ! empty( $wp->request ) ? '/' . trim( $wp->request, '/' ) . '/' : '/' );
    echo '<meta name="description" content="' . esc_attr( $desc ) . '" />' . "\n";
    if ( is_404() || is_search() ) {
        echo '<meta name="robots" content="noindex, follow" />' . "\n";
    } else {
        echo '<link rel="canonical" href="' . esc_url( $canonical ) . '" />' . "\n";
    }
    echo '<meta property="og:type" content="' . esc_attr( $og_type ) . '" />' . "\n";
    echo '<meta property="og:title" content="' . esc_attr( $title ) . '" />' . "\n";
    echo '<meta property="og:description" content="' . esc_attr( $desc ) . '" />' . "\n";
    echo '<meta property="og:url" content="' . esc_url( $canonical ) . '" />' . "\n";
    echo '<meta property="og:image" content="' . esc_url( $og_img ) . '" />' . "\n";
    if ( $og_img_w > 0 && $og_img_h > 0 ) {
        echo '<meta property="og:image:width" content="' . esc_attr( $og_img_w ) . '" />' . "\n";
        echo '<meta property="og:image:height" content="' . esc_attr( $og_img_h ) . '" />' . "\n";
    }
    echo '<meta name="twitter:card" content="summary_large_image" />' . "\n";
    echo '<meta name="twitter:image" content="' . esc_url( $og_img ) . '" />' . "\n";
}, 5 );

add_action( 'wp_footer', function () {
    if ( ! is_front_page() || is_admin() || ! shortcode_exists( 'pks_member_map' ) ) {
        return;
    }
    echo '<div class="pks-home-map-modal" data-pks-home-map-modal role="dialog" aria-modal="true" aria-label="বাংলাদেশ সদস্য মানচিত্র (৬৪ জেলা)">';
    echo '<div class="pks-home-map-dialog" data-pks-home-map-dialog>';
    echo '<button type="button" class="pks-home-map-close" data-pks-home-map-close aria-label="মানচিত্র বন্ধ করুন" title="বন্ধ করুন">&times;</button>';
    echo do_shortcode( '[pks_member_map default_district="ঢাকা" title="বাংলাদেশ সদস্য মানচিত্র (৬৪ জেলা)" kicker="লাইভ ৩ডি বাংলাদেশ ম্যাপ · ৬৪ জেলা"]' );
    echo '</div></div>';
}, 15 );
