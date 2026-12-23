<?php
/**
 * Plugin Name: Pensioners Welfare Demo Content
 * Description: Custom post types, interactive membership form, and full demo installer for Pensioners Welfare Association, Bangladesh.
 * Version: 2.1.2
 * Requires at least: 6.6
 * Requires PHP: 8.1
 */

defined( 'ABSPATH' ) || exit;
require_once __DIR__ . '/membership.php';
require_once __DIR__ . '/admin-menu.php';

function pks_register_content_types() {
    $locale_is_bengali = str_starts_with( get_user_locale(), 'bn' );
    $types = array(
        'pks_demand'  => array( 'Demands', 'Demand', 'দাবিসমূহ', 'দাবি', 'demand', 'dashicons-megaphone' ),
        'pks_profile' => array( 'Committee profiles', 'Committee profile', 'কমিটি ও সদস্য পরিচিতি', 'কমিটি সদস্য', 'profile', 'dashicons-groups' ),
    );
    foreach ( $types as $type => list( $plural, $single, $bn_plural, $bn_single, $slug, $icon ) ) {
        register_post_type(
            $type,
            array(
                'labels' => array(
                    'name'          => $locale_is_bengali ? $bn_plural : $plural,
                    'singular_name' => $locale_is_bengali ? $bn_single : $single,
                    'add_new_item'  => $locale_is_bengali ? 'নতুন যোগ করুন' : 'Add New ' . $single,
                ),
                'public'       => true,
                'has_archive'  => true,
                'show_in_rest' => true,
                'rewrite'      => array( 'slug' => $slug, 'with_front' => false ),
                'menu_icon'    => $icon,
                'supports'     => array( 'title', 'editor', 'excerpt', 'thumbnail', 'revisions', 'page-attributes' ),
            )
        );
    }

    register_taxonomy(
        'pks_member_group',
        array( 'pks_profile' ),
        array(
            'labels' => array(
                'name'          => $locale_is_bengali ? 'সদস্য শ্রেণি' : 'Member Groups',
                'singular_name' => $locale_is_bengali ? 'সদস্য শ্রেণি' : 'Member Group',
            ),
            'public'            => true,
            'hierarchical'      => true,
            'show_in_rest'      => true,
            'show_admin_column' => true,
            'rewrite'           => array( 'slug' => 'member-group' ),
        )
    );
}
add_action( 'init', 'pks_register_content_types' );

register_activation_hook( __FILE__, function () {
    pks_register_content_types();
    flush_rewrite_rules( false );
} );

function pks_demo_media() {
    require_once ABSPATH . 'wp-admin/includes/file.php';
    require_once ABSPATH . 'wp-admin/includes/media.php';
    require_once ABSPATH . 'wp-admin/includes/image.php';

    $labels = array(
        'logo-bn'     => 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ — বাংলা লোগো',
        'logo'        => 'Pensioners Welfare Association Bangladesh circular emblem logo',
        'seminar-pdf' => 'মতবিনিময় সভা — পেনশনার কল্যাণ সমিতি, বাংলাদেশ',
        'hero-1'      => 'অবসরপ্রাপ্ত প্রবীণ দম্পতি ও পরিবার',
        'hero-2'      => 'অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের মতবিনিময়',
        'hero-3'      => 'প্রবীণ নাগরিকদের পেনশন নথিপত্র পর্যালোচনা',
        'hero'        => 'পেনশনার কল্যাণ সমিতির আলোচনা সভা',
        'meeting'     => 'সমিতির সাধারণ সভা ও মতবিনিময়',
        'discussion'  => 'নীতিমালা নোট ও গবেষণা',
        'notes'       => 'সরকারি ও সাংগঠনিক নথিপত্র',
        'hall'        => 'সেমিনার ও বার্ষিক সাধারণ সভার মিলনায়তন',
        'leaflet'     => 'মূল বাংলা লিফলেট — পাতা ১ (১০ দফা ন্যায্য দাবি)',
        'leaflet-p2'  => 'মূল বাংলা লিফলেট — পাতা ২ (দাবি ও আহ্বান)',
        'member-m1'   => 'সদস্য পোর্ট্রেট — পুরুষ ১',
        'member-m2'   => 'সদস্য পোর্ট্রেট — পুরুষ ২',
        'member-m3'   => 'সদস্য পোর্ট্রেট — পুরুষ ৩',
        'member-m4'   => 'সদস্য পোর্ট্রেট — পুরুষ ৪',
        'member-f1'   => 'সদস্য পোর্ট্রেট — নারী ১',
        'member-f2'   => 'সদস্য পোর্ট্রেট — নারী ২',
        'member-f3'   => 'সদস্য পোর্ট্রেট — নারী ৩',
        'gallery-fellowship'  => 'পেনশনারদের প্রীতি সম্মিলন ও বাগান আড্ডা',
        'gallery-healthcheck' => 'বিনামূল্যে প্রবীণ স্বাস্থ্য পরীক্ষা ও রক্তচাপ ক্যাম্প',
        'gallery-roundtable'  => 'প্রবীণ প্রতিনিধিদের গোলটেবিল ও নীতি পরামর্শ সভা',
        'gallery-reunion'     => 'বার্ষিক পুনর্মিলনী ও প্রবীণ সদস্য সম্মাননা সন্ধ্যা',
        'gallery-medicine'      => 'ফ্রি ওষুধ বিতরণ ও ৬৫+ চিকিৎসাসেবা কর্মসূচি',
        'gallery-auditorium'    => 'কেন্দ্রীয় অডিটোরিয়ামে ১০ দফা দাবি ও মতবিনিময় সম্মেলন',
        'gallery-morning-walk'  => 'নদীর তীরে প্রবীণ সদস্যদের প্রাতঃভ্রমণ ও আনন্দ আড্ডা',
        'gallery-bouquet-honor' => 'অডিটোরিয়ামে জ্যেষ্ঠ সদস্যদের পুষ্পস্তবক দিয়ে সংবর্ধনা',
        'gallery-pitha-utsab'     => 'শীতকালীন পিঠা উৎসব ও প্রবীণ সদস্যদের চা-চক্র',
        'gallery-cultural-song'   => 'সাংস্কৃতিক অনুষ্ঠান ও হারমোনিয়ামসহ সংগীত সন্ধ্যা',
        'gallery-memory-album'    => 'পুরনো ছবির অ্যালবাম দেখে প্রবীণ সদস্যদের স্মৃতিচারণ',
        'gallery-library-books'   => 'প্রবীণ পাঠাগারে বই বিনিময় ও জ্ঞানচর্চা কর্মসূচি',
        'gallery-sports-badminton'=> 'শীতকালীন প্রবীণ ব্যাডমিন্টন খেলা ও শরীরচর্চা',
        'gallery-digital-literacy'=> 'প্রবীণ সদস্যদের স্মার্টফোন ও ডিজিটাল পেনশন কর্মশালা',
        'gallery-carrom-club'     => 'ক্লাব রুমে ইনডোর ক্যারম প্রতিযোগিতা ও প্রবীণ আড্ডা',
        'gallery-tree-planting'   => 'প্রবীণ সদস্যদের যৌথ বৃক্ষরোপণ ও পরিবেশবান্ধব সমাজসেবা',
        'annual-plan'             => 'বার্ষিক পরিকল্পনা ও রেজুলুশন পর্যালোচনা সভা',
        'district-network'        => '৬৪ জেলা ও ৮ বিভাগীয় সাংগঠনিক সমন্বয় নেটওয়ার্ক',
        'hero-cover-1'            => 'সুস্থ ও আনন্দময় অবসর জীবন — পেনশনার দম্পতি',
        'hero-cover-2'            => 'সমিতির কেন্দ্রীয় নির্বাহী পরিষদ ও মতবিনিময় প্যানেল',
        'member-m1-cutout'        => 'সভাপতি পোর্ট্রেট কাটআউট',
    );
    $media = array();
    foreach ( $labels as $key => $label ) {
        $ids = get_posts(
            array(
                'post_type'      => 'attachment',
                'post_status'    => 'inherit',
                'meta_key'       => '_pks_demo_media',
                'meta_value'     => $key,
                'posts_per_page' => 1,
                'fields'         => 'ids',
            )
        );
        if ( $ids ) {
            $media[ $key ] = (int) $ids[0];
            continue;
        }
        if ( 'logo-bn' === $key && is_readable( __DIR__ . '/media/logo-bn.png' ) ) {
            $name = 'logo-bn.png';
        } elseif ( 'logo' === $key && is_readable( __DIR__ . '/media/logo.png' ) ) {
            $name = 'logo.png';
        } elseif ( is_readable( __DIR__ . '/media/' . $key . '.png' ) ) {
            $name = $key . '.png';
        } else {
            $name = $key . '.jpg';
        }
        $mime = str_ends_with( $name, '.png' ) ? 'image/png' : 'image/jpeg';
        $path = __DIR__ . '/media/' . $name;
        if ( ! is_readable( $path ) ) {
            continue;
        }
        $upload = wp_upload_bits( $name, null, file_get_contents( $path ) );
        if ( $upload['error'] ) {
            return new WP_Error( 'pks_upload', $upload['error'] );
        }
        $attachment = wp_insert_attachment(
            array(
                'post_title'     => $label,
                'post_mime_type' => $mime,
                'post_status'    => 'inherit',
                'meta_input'     => array( '_pks_demo_media' => $key, '_wp_attachment_image_alt' => $label ),
            ),
            $upload['file'],
            0,
            true
        );
        if ( is_wp_error( $attachment ) ) {
            wp_delete_file( $upload['file'] );
            return $attachment;
        }
        wp_update_attachment_metadata( $attachment, wp_generate_attachment_metadata( $attachment, $upload['file'] ) );
        $media[ $key ] = $attachment;
    }
    return $media;
}

function pks_install_primary_navigation( $force = false ) {
    $header_file = get_template_directory() . '/parts/header.html';
    $raw_header  = is_readable( $header_file ) ? file_get_contents( $header_file ) : '';
    $header      = get_block_template( get_stylesheet() . '//header', 'wp_template_part' );
    $source      = ( $raw_header && str_contains( $raw_header, '<!-- wp:navigation-link' ) ) ? $raw_header : ( $header ? $header->content : '' );

    if ( ! $source || ! str_contains( $source, '<!-- wp:navigation-link' ) ) {
        return true;
    }
    if ( ! preg_match( '/<!-- wp:navigation (\{[^\r\n]+\}) -->\s*(.*?)\s*<!-- \/wp:navigation -->/s', $source, $matches ) ) {
        return new WP_Error( 'pks_navigation', 'The primary navigation template could not be read.' );
    }

    $menu = get_page_by_path( 'pks-primary-menu', OBJECT, 'wp_navigation' );
    if ( $menu && $force ) {
        $menu_id = wp_update_post( wp_slash( array(
            'ID'           => $menu->ID,
            'post_content' => $matches[2],
        ) ), true );
    } else {
        $menu_id = $menu ? $menu->ID : wp_insert_post( wp_slash( array(
            'post_type'    => 'wp_navigation',
            'post_status'  => 'publish',
            'post_name'    => 'pks-primary-menu',
            'post_title'   => 'Primary menu',
            'post_content' => $matches[2],
        ) ), true );
    }
    if ( is_wp_error( $menu_id ) ) {
        return $menu_id;
    }

    $attributes        = json_decode( $matches[1], true );
    $attributes['ref'] = $menu_id;
    $content           = str_replace(
        $matches[0],
        get_comment_delimited_block_content( 'core/navigation', $attributes, '' ),
        $source
    );
    $part = array(
        'post_type'    => 'wp_template_part',
        'post_status'  => 'publish',
        'post_name'    => 'header',
        'post_title'   => 'Header',
        'post_content' => $content,
    );
    if ( $header && ! empty( $header->wp_id ) ) {
        $part['ID'] = $header->wp_id;
    }
    $part_id = wp_insert_post( wp_slash( $part ), true );
    if ( is_wp_error( $part_id ) ) {
        return $part_id;
    }
    $theme = wp_set_object_terms( $part_id, get_stylesheet(), 'wp_theme' );
    if ( is_wp_error( $theme ) ) {
        return $theme;
    }
    $area = wp_set_object_terms( $part_id, 'header', 'wp_template_part_area' );
    return is_wp_error( $area ) ? $area : true;
}

function pks_install_demo( $force = false ) {
    if ( ! $force && '2.1.0' === get_option( 'pks_demo_installed' ) ) {
        return true;
    }
    $entries = json_decode( file_get_contents( __DIR__ . '/content.json' ), true );
    if ( ! is_array( $entries ) ) {
        return new WP_Error( 'pks_bad_seed', 'The demo content file could not be read.' );
    }
    $media = pks_demo_media();
    if ( is_wp_error( $media ) ) {
        return $media;
    }

    $categories = array();
    $cat_defs = array(
        'news'          => 'News and activities',
        'notices'       => 'Notices',
        'govt-notices'  => 'সরকারি নোটিশ (Government Notices)',
        'tv-news'       => 'টিভি নিউজ (TV News)',
        'newspaper'     => 'নিউজপেপার (Newspaper)',
        'online-portal' => 'অনলাইন পোর্টাল (Online Portal)',
    );
    foreach ( $cat_defs as $slug => $name ) {
        $term   = get_term_by( 'slug', $slug, 'category' );
        $result = $term ? array( 'term_id' => $term->term_id ) : wp_insert_term( $name, 'category', array( 'slug' => $slug ) );
        if ( is_wp_error( $result ) ) {
            return $result;
        }
        $categories[ $slug ] = (int) $result['term_id'];
    }

    $member_groups = array();
    foreach ( pks_member_group_catalog() as $slug => $meta_info ) {
        $name   = $meta_info['label'];
        $term   = get_term_by( 'slug', $slug, 'pks_member_group' );
        $result = $term ? array( 'term_id' => $term->term_id ) : wp_insert_term( $name, 'pks_member_group', array( 'slug' => $slug ) );
        if ( is_wp_error( $result ) ) {
            return $result;
        }
        $member_groups[ $slug ] = (int) $result['term_id'];
    }

    $home = 0;
    foreach ( $entries as $index => $entry ) {
        $type     = $entry['kind'];
        $seed_key = $type . ':' . $entry['slug'];
        $matching = get_posts( array(
            'post_type'      => $type,
            'post_status'    => 'any',
            'posts_per_page' => 1,
            'fields'         => 'ids',
            'meta_key'       => '_pks_demo_entry',
            'meta_value'     => $seed_key,
        ) );

        $content = $entry['content'];
        foreach ( $media as $key => $attachment ) {
            $image_url = wp_get_attachment_url( $attachment );
            $content   = str_replace( '{{media:' . $key . '}}', esc_url_raw( $image_url ), $content );
        }
        foreach ( $categories as $slug => $id ) {
            $content = str_replace( '"{{category:' . $slug . '}}"', (string) $id, $content );
        }
        foreach ( $member_groups as $slug => $id ) {
            $content = str_replace( '"{{group:' . $slug . '}}"', (string) $id, $content );
        }

        $meta = array( '_pks_demo_entry' => $seed_key );
        if ( ! empty( $entry['meta'] ) && is_array( $entry['meta'] ) ) {
            foreach ( $entry['meta'] as $mkey => $mval ) {
                $meta[ $mkey ] = $mval;
            }
        }

        $post = array(
            'post_type'    => $type,
            'post_status'  => ! empty( $entry['status'] ) ? $entry['status'] : 'publish',
            'post_name'    => $entry['slug'],
            'post_title'   => $entry['title'],
            'post_excerpt' => $entry['summary'],
            'post_content' => $content,
            'menu_order'   => $index,
            'meta_input'   => $meta,
        );
        if ( ! empty( $entry['category'] ) ) {
            $cat_list = is_array( $entry['category'] ) ? $entry['category'] : array( $entry['category'] );
            $cat_ids  = array();
            foreach ( $cat_list as $c_slug ) {
                if ( isset( $categories[ $c_slug ] ) ) {
                    $cat_ids[] = $categories[ $c_slug ];
                }
            }
            if ( $cat_ids ) {
                $post['post_category'] = $cat_ids;
            }
        }

        if ( $matching ) {
            $id = (int) $matching[0];
            if ( $force ) {
                $post['ID'] = $id;
                wp_update_post( wp_slash( $post ) );
            }
        } else {
            $id = wp_insert_post( wp_slash( $post ), true );
            if ( is_wp_error( $id ) ) {
                return $id;
            }
        }

        if ( ! empty( $entry['member_group'] ) ) {
            $term_ids = array();
            foreach ( (array) $entry['member_group'] as $grp_slug ) {
                if ( isset( $member_groups[ $grp_slug ] ) ) {
                    $term_ids[] = $member_groups[ $grp_slug ];
                }
            }
            if ( $term_ids ) {
                wp_set_object_terms( $id, $term_ids, 'pks_member_group', false );
            }
        }

        if ( 'home' === $entry['slug'] ) {
            $home = $id;
        }
        if ( ! empty( $entry['image'] ) && isset( $media[ $entry['image'] ] ) ) {
            set_post_thumbnail( $id, $media[ $entry['image'] ] );
        }
    }

    $menu = pks_install_primary_navigation( $force );
    if ( is_wp_error( $menu ) ) {
        return $menu;
    }

    update_option( 'blogname', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ' );
    update_option( 'blogdescription', 'Pensioners Welfare Association, Bangladesh' );
    update_option( 'show_on_front', 'page' );
    if ( $home ) {
        update_option( 'page_on_front', $home );
    }
    global $wp_rewrite;
    $wp_rewrite->set_permalink_structure( '/updates/%postname%/' );
    $wp_rewrite->init();
    update_option( 'blog_public', 0 );
    $primary_logo = isset( $media['logo-bn'] ) ? $media['logo-bn'] : ( isset( $media['logo'] ) ? $media['logo'] : 0 );
    if ( $primary_logo ) {
        set_theme_mod( 'custom_logo', $primary_logo );
        update_option( 'site_icon', $primary_logo );
    }
    update_option( 'pks_demo_installed', '2.1.0', false );
    flush_rewrite_rules( false );
    return true;
}

function pks_bn_digits( $value ) {
    return strtr( (string) $value, array( '0' => '০', '1' => '১', '2' => '২', '3' => '৩', '4' => '৪', '5' => '৫', '6' => '৬', '7' => '৭', '8' => '৮', '9' => '৯' ) );
}

function pks_district_division_map() {
    return array(
        'ঢাকা' => array( 'ঢাকা', 'গাজীপুর', 'নারায়ণগঞ্জ', 'নরসিংদী', 'মুন্সীগঞ্জ', 'মানিকগঞ্জ', 'টাঙ্গাইল', 'কিশোরগঞ্জ', 'ফরিদপুর', 'গোপালগঞ্জ', 'মাদারীপুর', 'রাজবাড়ী', 'শরীয়তপুর' ),
        'চট্টগ্রাম' => array( 'চট্টগ্রাম', 'কক্সবাজার', 'কুমিল্লা', 'ব্রাহ্মণবাড়িয়া', 'চাঁদপুর', 'ফেনী', 'লক্ষ্মীপুর', 'নোয়াখালী', 'রাঙ্গামাটি', 'খাগড়াছড়ি', 'বান্দরবান' ),
        'রাজশাহী' => array( 'রাজশাহী', 'নাটোর', 'নওগাঁ', 'চাঁপাইনবাবগঞ্জ', 'পাবনা', 'সিরাজগঞ্জ', 'বগুড়া', 'জয়পুরহাট' ),
        'খুলনা' => array( 'খুলনা', 'বাগেরহাট', 'সাতক্ষীরা', 'যশোর', 'ঝিনাইদহ', 'মাগুরা', 'নড়াইল', 'কুষ্টিয়া', 'চুয়াডাঙ্গা', 'মেহেরপুর' ),
        'সিলেট' => array( 'সিলেট', 'মৌলভীবাজার', 'হবিগঞ্জ', 'সুনামগঞ্জ' ),
        'বরিশাল' => array( 'বরিশাল', 'ভোলা', 'ঝালকাঠি', 'পিরোজপুর', 'বরগুনা', 'পটুয়াখালী' ),
        'রংপুর' => array( 'রংপুর', 'দিনাজপুর', 'কুড়িগ্রাম', 'গাইবান্ধা', 'নীলফামারী', 'লালমনিরহাট', 'ঠাকুরগাঁও', 'পঞ্চগড়' ),
        'ময়মনসিংহ' => array( 'ময়মনসিংহ', 'জামালপুর', 'শেরপুর', 'নেত্রকোণা' ),
    );
}

function pks_district_en_aliases() {
    return array(
        'ঢাকা' => 'dhaka', 'গাজীপুর' => 'gazipur', 'নারায়ণগঞ্জ' => 'narayanganj', 'নরসিংদী' => 'narsingdi',
        'মুন্সীগঞ্জ' => 'munshiganj', 'মানিকগঞ্জ' => 'manikganj', 'টাঙ্গাইল' => 'tangail', 'কিশোরগঞ্জ' => 'kishoreganj',
        'ফরিদপুর' => 'faridpur', 'গোপালগঞ্জ' => 'gopalganj', 'মাদারীপুর' => 'madaripur', 'রাজবাড়ী' => 'rajbari', 'শরীয়তপুর' => 'shariatpur',
        'চট্টগ্রাম' => 'chattogram chittagong', 'কক্সবাজার' => 'coxs bazar coxsbazar', 'কুমিল্লা' => 'cumilla comilla',
        'ব্রাহ্মণবাড়িয়া' => 'brahmanbaria', 'চাঁদপুর' => 'chandpur', 'ফেনী' => 'feni', 'লক্ষ্মীপুর' => 'lakshmipur',
        'নোয়াখালী' => 'noakhali', 'রাঙ্গামাটি' => 'rangamati', 'খাগড়াছড়ি' => 'khagrachhari', 'বান্দরবান' => 'bandarban',
        'রাজশাহী' => 'rajshahi', 'নাটোর' => 'natore', 'নওগাঁ' => 'naogaon', 'চাঁপাইনবাবগঞ্জ' => 'chapainawabganj nawabganj',
        'পাবনা' => 'pabna', 'সিরাজগঞ্জ' => 'sirajganj', 'বগুড়া' => 'bogura bogra', 'জয়পুরহাট' => 'joypurhat',
        'খুলনা' => 'khulna', 'বাগেরহাট' => 'bagerhat', 'সাতক্ষীরা' => 'satkhira', 'যশোর' => 'jashore jessore',
        'ঝিনাইদহ' => 'jhenaidah', 'মাগুরা' => 'magura', 'নড়াইল' => 'narail', 'কুষ্টিয়া' => 'kushtia', 'চুয়াডাঙ্গা' => 'chuadanga', 'মেহেরপুর' => 'meherpur',
        'সিলেট' => 'sylhet', 'মৌলভীবাজার' => 'moulvibazar maulvibazar', 'হবিগঞ্জ' => 'habiganj', 'সুনামগঞ্জ' => 'sunamganj',
        'বরিশাল' => 'barishal barisal', 'ভোলা' => 'bhola', 'ঝালকাঠি' => 'jhalokathi jhalokati', 'পিরোজপুর' => 'pirojpur', 'বরগুনা' => 'barguna', 'পটুয়াখালী' => 'patuakhali',
        'রংপুর' => 'rangpur', 'দিনাজপুর' => 'dinajpur', 'কুড়িগ্রাম' => 'kurigram', 'গাইবান্ধা' => 'gaibandha',
        'নীলফামারী' => 'nilphamari', 'লালমনিরহাট' => 'lalmonirhat', 'ঠাকুরগাঁও' => 'thakurgaon', 'পঞ্চগড়' => 'panchagarh',
        'ময়মনসিংহ' => 'mymensingh', 'জামালপুর' => 'jamalpur', 'শেরপুর' => 'sherpur', 'নেত্রকোণা' => 'netrokona netrakona',
        'বাংলাদেশের বাইরে' => 'abroad overseas',
    );
}

function pks_all_districts_flat() {
    $list = array();
    foreach ( pks_district_division_map() as $districts ) {
        foreach ( $districts as $d ) {
            $list[] = $d;
        }
    }
    $list[] = 'বাংলাদেশের বাইরে';
    return $list;
}

function pks_extract_district( $raw_district, $present_addr = '' ) {
    $raw = trim( (string) $raw_district );
    if ( '' !== $raw ) {
        return $raw;
    }
    $addr = trim( (string) $present_addr );
    if ( '' === $addr ) {
        return 'ঢাকা';
    }
    foreach ( pks_district_division_map() as $districts ) {
        foreach ( $districts as $d ) {
            if ( false !== mb_stripos( $addr, $d, 0, 'UTF-8' ) ) {
                return $d;
            }
        }
    }
    if ( false !== mb_stripos( $addr, 'বাইরে', 0, 'UTF-8' ) ) {
        return 'বাংলাদেশের বাইরে';
    }
    $parts = preg_split( '/[,،]+/u', $addr );
    $last  = trim( (string) end( $parts ) );
    return '' !== $last ? $last : 'অন্যান্য';
}

function pks_district_to_division( $district, $fallback_addr = '' ) {
    $d = pks_extract_district( $district, $fallback_addr );
    foreach ( pks_district_division_map() as $division => $districts ) {
        if ( in_array( $d, $districts, true ) || $d === $division ) {
            return $division;
        }
    }
    if ( false !== mb_stripos( $d . ' ' . $fallback_addr, 'বাইরে', 0, 'UTF-8' ) ) {
        return 'প্রবাসী / অন্যান্য';
    }
    return 'অন্যান্য';
}

function pks_member_group_catalog() {
    return array(
        'founder'        => array( 'label' => 'প্রতিষ্ঠাতাগণ (Founders)', 'route' => '/founders/' ),
        'advisory'       => array( 'label' => 'উপদেষ্টা কমিটি (Advisory)', 'route' => '/advisory-committee/' ),
        'committee'      => array( 'label' => 'নির্বাহী কমিটি (Executive)', 'route' => '/committee/' ),
        'citycorp-north' => array( 'label' => 'উত্তর সিটি কর্পোরেশন', 'route' => '/north-city-corporation/' ),
        'citycorp-south' => array( 'label' => 'দক্ষিণ সিটি কর্পোরেশন', 'route' => '/south-city-corporation/' ),
        'citycorp'       => array( 'label' => 'সিটি কর্পোরেশন (সমন্বিত)', 'route' => '/city-corporation-committees/' ),
        'divisional'     => array( 'label' => 'বিভাগীয় কমিটি (৮ বিভাগ)', 'route' => '/divisional-committees/' ),
        'district'       => array( 'label' => 'জেলা কমিটি (৬৪ জেলা)', 'route' => '/branches/' ),
        'upazila'        => array( 'label' => 'উপজেলা কমিটি (৪৯৫ উপজেলা)', 'route' => '/upazila-committees/' ),
        'member'         => array( 'label' => 'সাধারণ সদস্য (তালিকা ও ৩ডি ম্যাপ)', 'route' => '/general-members/' ),
    );
}

function pks_ensure_member_group_terms() {
    if ( ! taxonomy_exists( 'pks_member_group' ) ) {
        return;
    }
    if ( '2' === get_option( 'pks_member_groups_ver', '' ) ) {
        return;
    }
    foreach ( pks_member_group_catalog() as $slug => $info ) {
        $term = get_term_by( 'slug', $slug, 'pks_member_group' );
        if ( $term && ! is_wp_error( $term ) ) {
            if ( $term->name !== $info['label'] ) {
                wp_update_term( (int) $term->term_id, 'pks_member_group', array( 'name' => $info['label'] ) );
            }
        } else {
            wp_insert_term( $info['label'], 'pks_member_group', array( 'slug' => $slug ) );
        }
    }
    update_option( 'pks_member_groups_ver', '2', true );
}
add_action( 'init', 'pks_ensure_member_group_terms', 20 );

function pks_all_upazilas_list() {
    static $cache = null;
    if ( null !== $cache ) {
        return $cache;
    }
    $json_path = plugin_dir_path( __FILE__ ) . 'upazilas.json';
    $cache     = array();
    if ( file_exists( $json_path ) ) {
        $decoded = json_decode( (string) file_get_contents( $json_path ), true );
        if ( is_array( $decoded ) ) {
            $cache = $decoded;
        }
    }
    return $cache;
}

function pks_resolve_upazila_entry( $raw_upz, $dist_hint = '' ) {
    $clean = trim( (string) $raw_upz );
    if ( '' === $clean ) {
        return array( 'bn' => '', 'dist' => $dist_hint );
    }
    if ( preg_match( '/^(.+?)\s*\(([^)]+)\)\s*$/u', $clean, $m ) ) {
        $clean     = trim( $m[1] );
        $dist_hint = $dist_hint ?: trim( $m[2] );
    }
    $clean = trim( preg_replace( '/\s*উপজেলা$/u', '', $clean ) );
    $best  = null;
    foreach ( pks_all_upazilas_list() as $u ) {
        $u_bn   = trim( (string) ( $u['bn'] ?? '' ) );
        $u_dist = trim( (string) ( $u['dist'] ?? '' ) );
        if ( $u_bn === $clean ) {
            if ( '' !== $dist_hint && $u_dist === $dist_hint ) {
                return array( 'bn' => $u_bn, 'dist' => $u_dist );
            }
            if ( null === $best ) {
                $best = array( 'bn' => $u_bn, 'dist' => $u_dist );
            }
        }
    }
    return $best ?: array( 'bn' => $clean, 'dist' => $dist_hint );
}

function pks_get_profile_role_badges( $pid ) {
    $map = array(
        'founder'        => 'প্রতিষ্ঠাতা সদস্য',
        'committee'      => 'কেন্দ্রীয় নির্বাহী কমিটি',
        'advisory'       => 'উপদেষ্টা পরিষদ',
        'divisional'     => 'বিভাগীয় সমন্বয়ক',
        'district'       => 'জেলা সমন্বয়ক',
        'upazila'        => 'উপজেলা কমিটি',
        'citycorp-north' => 'উত্তর সিটি কর্পোরেশন',
        'citycorp-south' => 'দক্ষিণ সিটি কর্পোরেশন',
        'citycorp'       => 'সিটি কর্পোরেশন সমন্বয়ক',
        'member'         => 'নিবন্ধিত সদস্য',
    );
    $badges = array();
    $extra  = trim( (string) get_post_meta( $pid, '_pks_extra_roles', true ) );
    if ( '' !== $extra ) {
        foreach ( preg_split( '/[|,·]+/u', $extra ) as $part ) {
            $part = trim( $part );
            if ( '' !== $part && ! in_array( $part, $badges, true ) ) {
                $badges[] = $part;
            }
        }
    }
    $terms = wp_get_object_terms( (int) $pid, 'pks_member_group', array( 'fields' => 'slugs' ) );
    if ( ! is_wp_error( $terms ) ) {
        foreach ( $map as $slug => $label ) {
            if ( in_array( $slug, $terms, true ) && ! in_array( $label, $badges, true ) ) {
                $badges[] = $label;
            }
        }
    }
    return $badges;
}

add_shortcode( 'pks_member_table', function ( $atts = array() ) {
    $atts = shortcode_atts(
        array(
            'group'        => 'member',
            'design'       => 'auto',
            'default_tier' => 'all',
            'default_view' => 'cards',
            'per_page'     => '12',
            'title'        => 'অনুমোদিত সদস্যদের তালিকা',
            'kicker'       => 'নিবন্ধিত ও যাচাইকৃত সদস্যবৃন্দ · VERIFIED DIRECTORY',
        ),
        $atts,
        'pks_member_table'
    );

    $allowed_groups = array( 'member', 'committee', 'founder', 'advisory', 'divisional', 'district', 'upazila', 'citycorp', 'citycorp-north', 'citycorp-south' );
    $group          = in_array( $atts['group'], $allowed_groups, true ) ? $atts['group'] : 'member';
    $design_map     = array(
        'member'         => 'general',
        'committee'      => 'executive',
        'founder'        => 'founder',
        'advisory'       => 'advisory',
        'divisional'     => 'regional',
        'district'       => 'regional',
        'upazila'        => 'regional',
        'citycorp'       => 'regional',
        'citycorp-north' => 'regional',
        'citycorp-south' => 'regional',
    );
    $allowed_designs = array( 'general', 'executive', 'founder', 'advisory', 'regional' );
    $design          = in_array( $atts['design'], $allowed_designs, true ) ? $atts['design'] : ( $design_map[ $group ] ?? 'general' );
    $is_committee    = ( 'committee' === $group );
    $is_general_dir  = ( 'member' === $group );
    $is_founder      = ( 'founder' === $group );
    $is_regional     = in_array( $group, array( 'divisional', 'district', 'upazila', 'citycorp', 'citycorp-north', 'citycorp-south' ), true );
    $default_tier    = in_array( $atts['default_tier'], array( 'all', 'general', 'life' ), true ) ? $atts['default_tier'] : 'all';
    $per_page        = max( 4, (int) $atts['per_page'] );

    $members = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => -1,
        'no_found_rows'  => true,
        'orderby'        => $is_general_dir ? 'date' : 'menu_order',
        'order'          => $is_general_dir ? 'DESC' : 'ASC',
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => $group,
            ),
        ),
    ) );
    if ( empty( $members ) ) {
        return '<p>এখনো কোনো তালিকাভুক্ত সদস্য পাওয়া যায়নি।</p>';
    }

    $life_count     = 0;
    $general_count  = 0;
    $dist_aliases   = pks_district_en_aliases();
    $div_map        = pks_district_division_map();
    $div_counts     = array();
    $dist_counts    = array();
    $dist_to_div    = array();
    $service_counts = array();
    $rows_data      = array();

    foreach ( $div_map as $div_name => $d_list ) {
        foreach ( $d_list as $d_name ) {
            $dist_to_div[ $d_name ] = $div_name;
        }
    }
    $dist_to_div['বাংলাদেশের বাইরে'] = 'প্রবাসী / অন্যান্য';

    foreach ( $members as $idx => $m ) {
        $pid          = $m->ID;
        $serial_bn    = pks_bn_digits( sprintf( '%02d', $idx + 1 ) );
        $fallback_pfx = sprintf( 'PWAB-%s-%03d', current_time( 'Y' ), $idx + 1 );
        $mno          = get_post_meta( $pid, '_pks_member_no', true ) ?: $fallback_pfx;
        $name_bn      = get_post_meta( $pid, '_pks_member_name_bn', true );
        $employer     = get_post_meta( $pid, '_pks_member_employer', true ) ?: ( $m->post_excerpt ?: 'পেনশনার কল্যাণ সমিতি' );
        $service      = get_post_meta( $pid, '_pks_member_service_type', true ) ?: 'Civilian';
        // Privacy: full present address is read only to derive district/
        // division internally; SSR cards and data-search below must only
        // ever contain upazila + district, never the full address.
        $present_addr = get_post_meta( $pid, '_pks_member_present_addr', true ) ?: '';
        $raw_district = get_post_meta( $pid, '_pks_member_district', true );
        $district     = pks_extract_district( $raw_district, $present_addr );
        if ( '' === trim( (string) $raw_district ) && ! in_array( $district, pks_all_districts_flat(), true ) ) {
            // Extract fell back to an address fragment (e.g. postcode);
            // that fragment is part of the private address, do not publish.
            $district = 'অন্যান্য';
        }
        $division     = get_post_meta( $pid, '_pks_member_division', true ) ?: pks_district_to_division( $district, $present_addr );
        $upazila      = trim( (string) get_post_meta( $pid, '_pks_member_upazila', true ) );
        $public_addr  = $upazila ? $upazila . ', ' . $district : $district;
        $tier         = get_post_meta( $pid, '_pks_member_tier', true ) ?: ( $is_general_dir ? 'সাধারণ সদস্য' : 'নির্বাহী পরিষদ' );
        $ftier        = get_post_meta( $pid, '_pks_founder_tier', true ) ?: '4';
        $is_life      = $is_founder ? ( '1' === (string) $ftier ) : ( ! $is_general_dir ? ( $idx < 2 ) : ( false !== strpos( $tier, 'আজীবন' ) || false !== stripos( $tier, 'Life' ) ) );

        if ( $is_life ) {
            ++$life_count;
        } else {
            ++$general_count;
        }
        $div_counts[ $division ]     = ( $div_counts[ $division ] ?? 0 ) + 1;
        $dist_counts[ $district ]    = ( $dist_counts[ $district ] ?? 0 ) + 1;
        $dist_to_div[ $district ]    = $division;
        $service_counts[ $service ]  = ( $service_counts[ $service ] ?? 0 ) + 1;

        $d_alias     = $dist_aliases[ $district ] ?? '';
        $roles       = pks_get_profile_role_badges( $pid );
        // data-search is a public HTML attribute: upazila/district only,
        // never the full present address.
        $search_blob = mb_strtolower( trim( $mno . ' ' . $name_bn . ' ' . $m->post_title . ' ' . $employer . ' ' . $public_addr . ' ' . $district . ' ' . $d_alias . ' ' . $division . ' ' . $service . ' ' . $tier . ' ' . implode( ' ', $roles ) ), 'UTF-8' );

        $rows_data[] = array(
            'id'           => $pid,
            'serial_bn'    => $serial_bn,
            'mno'          => $mno,
            'name_bn'      => $name_bn,
            'name_en'      => $m->post_title,
            'employer'     => $employer,
            'service'      => $service,
            // Legacy field name kept for card templates; value is now
            // only upazila + district (see $public_addr above).
            'present_addr' => $public_addr,
            'district'     => $district,
            'upazila'      => $upazila,
            'dist_aliases' => $d_alias,
            'division'     => $division,
            'tier'         => $tier,
            'roles'        => $roles,
            'ftier'        => (string) $ftier,
            'is_life'      => $is_life,
            'link'         => get_permalink( $pid ),
            'avatar'       => get_the_post_thumbnail( $pid, 'medium', array( 'class' => 'pks-roster-avatar-img', 'decoding' => 'async' ) ),
            'search_blob'  => $search_blob,
        );
    }

    arsort( $dist_counts );
    $division_order = array_keys( $div_map );
    $ordered_divs   = array();
    foreach ( $division_order as $dv ) {
        $ordered_divs[ $dv ] = $div_counts[ $dv ] ?? 0;
    }
    foreach ( $div_counts as $dv => $cnt ) {
        if ( ! isset( $ordered_divs[ $dv ] ) ) {
            $ordered_divs[ $dv ] = $cnt;
        }
    }
    $all_districts = pks_all_districts_flat();
    foreach ( array_keys( $dist_counts ) as $dc ) {
        if ( ! in_array( $dc, $all_districts, true ) ) {
            $all_districts[] = $dc;
        }
    }

    $tot_count  = count( $rows_data );
    $tot_bn     = pks_bn_digits( $tot_count );
    $life_bn    = pks_bn_digits( $life_count );
    $gen_bn     = pks_bn_digits( $general_count );
    $dist_total = pks_bn_digits( count( $dist_counts ) );
    $div_total  = pks_bn_digits( count( $ordered_divs ) );
    $uid        = wp_unique_id( 'pks-roster-' );
    $init_count = ( 'general' === $default_tier ) ? $general_count : ( ( 'life' === $default_tier ) ? $life_count : $tot_count );

    $count_headline = 'মোট ' . esc_html( pks_bn_digits( $init_count ) ) . ' জন সদস্য তালিকাভুক্ত · ৬৪ জেলা ও ' . esc_html( $div_total ) . 'টি বিভাগ';
    if ( $is_committee ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন নির্বাহী কমিটির সদস্য তালিকাভুক্ত';
    } elseif ( $is_founder ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন প্রতিষ্ঠাতা সদস্য তালিকাভুক্ত';
    } elseif ( 'advisory' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন উপদেষ্টা পরিষদের সদস্য তালিকাভুক্ত';
    } elseif ( 'divisional' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . 'টি বিভাগীয় কমিটির সমন্বয়ক ও পরিচিতি তালিকাভুক্ত';
    } elseif ( 'district' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . 'টি জেলা কমিটির সমন্বয়ক তালিকাভুক্ত';
    } elseif ( 'citycorp' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . 'টি সিটি কর্পোরেশন কমিটির ইউনিট তালিকাভুক্ত';
    } elseif ( 'citycorp-north' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন উত্তর সিটি কর্পোরেশন কমিটির সদস্য ও সমন্বয়ক তালিকাভুক্ত';
    } elseif ( 'citycorp-south' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন দক্ষিণ সিটি কর্পোরেশন কমিটির সদস্য ও সমন্বয়ক তালিকাভুক্ত';
    }
    ob_start();
    ?>
    <div id="<?php echo esc_attr( $uid ); ?>" class="pks-roster pks-member-table alignwide is-design-<?php echo esc_attr( $design ); ?> is-group-<?php echo esc_attr( $group ); ?> <?php echo ! $is_general_dir ? 'is-committee-roster' : ''; ?>" data-pks-roster data-group="<?php echo esc_attr( $group ); ?>" data-design="<?php echo esc_attr( $design ); ?>" data-default-tier="<?php echo esc_attr( $default_tier ); ?>" data-default-perpage="<?php echo esc_attr( (string) $per_page ); ?>" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
        <div class="pks-roster-head">
            <div class="pks-roster-title-wrap">
                <span class="pks-roster-kicker"><?php echo esc_html( $atts['kicker'] ); ?></span>
                <h3><?php echo esc_html( $atts['title'] ); ?></h3>
                <p class="pks-roster-count" data-pks-roster-count><?php echo $count_headline; ?></p>
            </div>
            <div class="pks-roster-controls">
                <label class="screen-reader-text" for="<?php echo esc_attr( $uid ); ?>-q">সদস্য খুঁজুন</label>
                <input id="<?php echo esc_attr( $uid ); ?>-q" type="search" class="pks-roster-search" data-pks-roster-search placeholder="<?php echo $is_regional ? 'নাম, অঞ্চল বা পদবি খুঁজুন...' : ( ! $is_general_dir ? 'নাম বা পদবি খুঁজুন...' : 'নাম, জেলা, দপ্তর বা আইডি খুঁজুন...' ); ?>">
                <?php if ( $is_general_dir ) : ?>
                <div class="pks-roster-filters" role="group" aria-label="সদস্য ধরন ফিল্টার">
                    <button type="button" class="pks-roster-filter <?php echo 'all' === $default_tier ? 'is-active' : ''; ?>" data-pks-roster-filter="all" aria-pressed="<?php echo 'all' === $default_tier ? 'true' : 'false'; ?>">সকল (<?php echo esc_html( $tot_bn ); ?>)</button>
                    <button type="button" class="pks-roster-filter is-green <?php echo 'general' === $default_tier ? 'is-active' : ''; ?>" data-pks-roster-filter="general" aria-pressed="<?php echo 'general' === $default_tier ? 'true' : 'false'; ?>">সাধারণ সদস্য (<?php echo esc_html( $gen_bn ); ?>)</button>
                    <button type="button" class="pks-roster-filter is-red <?php echo 'life' === $default_tier ? 'is-active' : ''; ?>" data-pks-roster-filter="life" aria-pressed="<?php echo 'life' === $default_tier ? 'true' : 'false'; ?>">আজীবন (<?php echo esc_html( $life_bn ); ?>)</button>
                </div>
                <?php endif; ?>
            </div>
        </div>

        <?php if ( 'district' === $group || 'divisional' === $group ) : ?>
        <div class="pks-roster-subfilters is-regional-subfilters" aria-label="<?php echo 'divisional' === $group ? 'বিভাগ অনুযায়ী বিভাগীয় কমিটি ফিল্টার' : 'বিভাগ অনুযায়ী জেলা কমিটি ফিল্টার'; ?>">
            <div class="pks-roster-select-wrap">
                <label for="<?php echo esc_attr( $uid ); ?>-div">বিভাগ:</label>
                <select id="<?php echo esc_attr( $uid ); ?>-div" class="pks-roster-select" data-pks-roster-division>
                    <option value="all">সকল বিভাগ (<?php echo esc_html( $div_total ); ?>টি)</option>
                    <?php foreach ( $ordered_divs as $div_name => $div_cnt ) : ?>
                        <?php if ( $div_cnt > 0 ) : ?>
                        <option value="<?php echo esc_attr( $div_name ); ?>"><?php echo esc_html( $div_name . ' (' . pks_bn_digits( $div_cnt ) . ')' ); ?></option>
                        <?php endif; ?>
                    <?php endforeach; ?>
                </select>
            </div>
            <?php if ( 'district' === $group ) : ?>
            <div class="pks-roster-select-wrap is-compact">
                <label for="<?php echo esc_attr( $uid ); ?>-pp">প্রতি পাতায়:</label>
                <select id="<?php echo esc_attr( $uid ); ?>-pp" class="pks-roster-select" data-pks-roster-perpage>
                    <option value="6" <?php selected( $per_page, 6 ); ?>>৬টি</option>
                    <option value="9" <?php selected( $per_page, 9 ); ?>>৯টি</option>
                    <option value="12" <?php selected( $per_page, 12 ); ?>>১২টি</option>
                    <option value="24" <?php selected( $per_page, 24 ); ?>>২৪টি</option>
                    <option value="all">সকল</option>
                </select>
            </div>
            <?php endif; ?>
            <button type="button" class="pks-roster-reset" data-pks-roster-reset hidden>✕ ফিল্টার মুছুন</button>
        </div>
        <?php endif; ?>

        <?php if ( $is_general_dir ) : ?>
        <div class="pks-roster-subfilters" aria-label="বিভাগ, জেলা ও চাকরির ধরন অনুযায়ী ফিল্টার">
            <div class="pks-roster-select-wrap">
                <label for="<?php echo esc_attr( $uid ); ?>-div">বিভাগ:</label>
                <select id="<?php echo esc_attr( $uid ); ?>-div" class="pks-roster-select" data-pks-roster-division>
                    <option value="all">সকল বিভাগ (<?php echo esc_html( $div_total ); ?>টি)</option>
                    <?php foreach ( $ordered_divs as $div_name => $div_cnt ) : ?>
                        <option value="<?php echo esc_attr( $div_name ); ?>"><?php echo esc_html( $div_name . ' (' . pks_bn_digits( $div_cnt ) . ')' ); ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="pks-roster-select-wrap">
                <label for="<?php echo esc_attr( $uid ); ?>-dist">জেলা (৬৪):</label>
                <select id="<?php echo esc_attr( $uid ); ?>-dist" class="pks-roster-select" data-pks-roster-district>
                    <option value="all" data-div="all" data-en="all">সকল জেলা (৬৪ জেলা)</option>
                    <?php foreach ( $all_districts as $dist_name ) :
                        $dcnt   = $dist_counts[ $dist_name ] ?? 0;
                        $d_lbl  = $dcnt > 0 ? $dist_name . ' (' . pks_bn_digits( $dcnt ) . ')' : $dist_name;
                        $d_en   = $dist_aliases[ $dist_name ] ?? '';
                        $d_div  = $dist_to_div[ $dist_name ] ?? '';
                    ?>
                        <option value="<?php echo esc_attr( $dist_name ); ?>" data-div="<?php echo esc_attr( $d_div ); ?>" data-en="<?php echo esc_attr( $d_en ); ?>"><?php echo esc_html( $d_lbl ); ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="pks-roster-select-wrap is-dist-search">
                <label for="<?php echo esc_attr( $uid ); ?>-dsearch">জেলা সার্চ:</label>
                <input id="<?php echo esc_attr( $uid ); ?>-dsearch" type="search" class="pks-roster-dist-search" data-pks-district-search list="<?php echo esc_attr( $uid ); ?>-dlist" placeholder="জেলা লিখে খুঁজুন (যেমন: ঢাকা / Bogura)...">
                <datalist id="<?php echo esc_attr( $uid ); ?>-dlist">
                    <?php foreach ( $all_districts as $dist_name ) : ?>
                        <option value="<?php echo esc_attr( $dist_name ); ?>"><?php echo esc_html( ( $dist_to_div[ $dist_name ] ?? '' ) . ' বিভাগ' ); ?></option>
                    <?php endforeach; ?>
                </datalist>
            </div>
            <div class="pks-roster-select-wrap">
                <label for="<?php echo esc_attr( $uid ); ?>-srv">চাকরি:</label>
                <select id="<?php echo esc_attr( $uid ); ?>-srv" class="pks-roster-select" data-pks-roster-service>
                    <option value="all">সকল ধরন</option>
                    <?php foreach ( $service_counts as $srv_name => $srv_cnt ) : ?>
                        <option value="<?php echo esc_attr( $srv_name ); ?>"><?php echo esc_html( $srv_name . ' (' . pks_bn_digits( $srv_cnt ) . ')' ); ?></option>
                    <?php endforeach; ?>
                </select>
            </div>
            <div class="pks-roster-select-wrap is-compact">
                <label for="<?php echo esc_attr( $uid ); ?>-pp">প্রতি পাতায়:</label>
                <select id="<?php echo esc_attr( $uid ); ?>-pp" class="pks-roster-select" data-pks-roster-perpage>
                    <option value="6" <?php selected( $per_page, 6 ); ?>>৬ জন</option>
                    <option value="12" <?php selected( $per_page, 12 ); ?>>১২ জন</option>
                    <option value="24" <?php selected( $per_page, 24 ); ?>>২৪ জন</option>
                    <option value="48" <?php selected( $per_page, 48 ); ?>>৪৮ জন</option>
                    <option value="all">সকল</option>
                </select>
            </div>
            <button type="button" class="pks-roster-reset" data-pks-roster-reset hidden>✕ ফিল্টার মুছুন</button>
        </div>

        <div class="pks-district-chips" role="group" aria-label="জেলাভিত্তিক দ্রুত ফিল্টার">
            <span class="pks-district-chips-label">জেলা ফিল্টার:</span>
            <button type="button" class="pks-district-chip is-active" data-pks-district-chip="all" aria-pressed="true">সকল জেলা</button>
            <?php foreach ( $dist_counts as $dist_name => $dist_cnt ) : ?>
                <button type="button" class="pks-district-chip" data-pks-district-chip="<?php echo esc_attr( $dist_name ); ?>" data-div="<?php echo esc_attr( $dist_to_div[ $dist_name ] ?? '' ); ?>" aria-pressed="false"><?php echo esc_html( $dist_name ); ?> <span>(<?php echo esc_html( pks_bn_digits( $dist_cnt ) ); ?>)</span></button>
            <?php endforeach; ?>
        </div>
        <?php endif; ?>

        <div class="pks-roster-list">
            <?php
            $resolve_cutout_avatar = function ( $profile_id, $fallback_html, $alt_text, $extra_class = '' ) {
                $thumb_id  = get_post_thumbnail_id( (int) $profile_id );
                $media_key = $thumb_id ? (string) get_post_meta( $thumb_id, '_pks_demo_media', true ) : '';
                if ( $media_key && is_readable( __DIR__ . '/media/' . $media_key . '-cutout.png' ) ) {
                    $cutout_url = plugins_url( 'media/' . $media_key . '-cutout.png', __FILE__ );
                    $classes    = trim( 'pks-roster-avatar-img ' . $extra_class );
                    return '<img src="' . esc_url( $cutout_url ) . '" alt="' . esc_attr( $alt_text ) . '" class="' . esc_attr( $classes ) . '" loading="lazy" decoding="async" />';
                }
                return $fallback_html;
            };
            $exec_counter       = 0;
            $exec_badge_icons   = array(
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>',
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/></svg>',
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"/></svg>',
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/></svg>',
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
            );
            $render_roster_card = function ( $r ) use ( $design, $resolve_cutout_avatar, &$exec_counter, $exec_badge_icons ) {
                $display_name = $r['name_bn'] ?: $r['name_en'];
                $initials     = mb_substr( $display_name, 0, 1 );
                $avatar_html  = $r['avatar'] ? $r['avatar'] : '<span class="pks-roster-initials">' . esc_html( $initials ) . '</span>';
                $short_tier   = preg_replace( '/\s*\([^)]*\)/u', '', (string) $r['tier'] );
                if ( '' === trim( $short_tier ) ) {
                    $short_tier = $r['tier'];
                }
                ?>
                <?php if ( 'general' === $design ) : ?>
                <article class="pks-roster-row pks-card-general <?php echo $r['is_life'] ? 'is-life' : 'is-general'; ?>" data-tier="<?php echo $r['is_life'] ? 'life' : 'general'; ?>" data-division="<?php echo esc_attr( $r['division'] ); ?>" data-district="<?php echo esc_attr( $r['district'] ); ?>" data-dist-en="<?php echo esc_attr( $r['dist_aliases'] ); ?>" data-service="<?php echo esc_attr( $r['service'] ); ?>" data-search="<?php echo esc_attr( $r['search_blob'] ); ?>">
                    <div class="pks-g-media">
                        <a class="pks-g-photo" href="<?php echo esc_url( $r['link'] ); ?>" aria-label="<?php echo esc_attr( $display_name ); ?>">
                            <?php echo $avatar_html; ?>
                        </a>
                        <span class="pks-g-ribbon <?php echo $r['is_life'] ? 'is-life' : ''; ?>"><?php echo esc_html( $short_tier ); ?></span>
                    </div>
                    <div class="pks-g-body">
                        <h4 class="pks-g-name">
                            <a class="pks-member-row-link" href="<?php echo esc_url( $r['link'] ); ?>"><?php echo esc_html( $display_name ); ?></a>
                        </h4>
                        <?php if ( $r['name_bn'] && $r['name_en'] !== $r['name_bn'] ) : ?>
                            <div class="pks-g-en"><?php echo esc_html( $r['name_en'] ); ?></div>
                        <?php endif; ?>
                        <?php
                        $lead_roles = array_values( array_diff( $r['roles'] ?? array(), array( 'নিবন্ধিত সদস্য' ) ) );
                        if ( ! empty( $lead_roles ) ) :
                            ?>
                            <div class="pks-card-roles">
                                <?php foreach ( array_slice( $lead_roles, 0, 2 ) as $rl ) : ?>
                                    <span class="pks-role-pill"><?php echo esc_html( $rl ); ?></span>
                                <?php endforeach; ?>
                            </div>
                        <?php endif; ?>
                        <p class="pks-g-bio"><?php echo esc_html( $r['employer'] ); ?><?php echo $r['present_addr'] ? ' · ' . esc_html( $r['present_addr'] ) : ''; ?></p>
                        <ul class="pks-g-meta">
                            <li>
                                <span class="pks-g-ico" aria-hidden="true">
                                    <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M15 8h2M15 12h2M7 16h10"/></svg>
                                </span>
                                <span><?php echo esc_html( 'সদস্য নং: ' . $r['mno'] ); ?></span>
                            </li>
                            <li>
                                <span class="pks-g-ico" aria-hidden="true">
                                    <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
                                </span>
                                <span><?php echo esc_html( $r['district'] . ' · ' . $r['service'] ); ?></span>
                            </li>
                        </ul>
                    </div>
                </article>
                <?php elseif ( 'founder' === $design ) : ?>
                <?php $founder_img_html = $resolve_cutout_avatar( $r['id'], $avatar_html, $display_name, 'pks-founder-cutout-img' ); ?>
                <article class="pks-roster-row pks-card-executive <?php echo $r['is_life'] ? 'is-life' : ''; ?>" data-tier="<?php echo $r['is_life'] ? 'life' : 'general'; ?>" data-division="<?php echo esc_attr( $r['division'] ); ?>" data-district="<?php echo esc_attr( $r['district'] ); ?>" data-dist-en="<?php echo esc_attr( $r['dist_aliases'] ); ?>" data-service="<?php echo esc_attr( $r['service'] ); ?>" data-search="<?php echo esc_attr( $r['search_blob'] ); ?>">
                    <a class="pks-exec-frame" href="<?php echo esc_url( $r['link'] ); ?>">
                        <span class="pks-exec-watermark" aria-hidden="true">FOUNDER</span>
                        <span class="pks-exec-portrait"><?php echo $founder_img_html; ?></span>
                        <span class="pks-exec-scrim" aria-hidden="true"></span>
                        <span class="pks-exec-overlay">
                            <span class="pks-exec-name"><?php echo esc_html( $display_name ); ?></span>
                            <span class="pks-exec-role"><?php echo esc_html( $short_tier ); ?></span>
                        </span>
                    </a>
                </article>
                <?php elseif ( 'advisory' === $design ) : ?>
                <article class="pks-roster-row pks-card-floating <?php echo $r['is_life'] ? 'is-life' : ''; ?>" data-tier="<?php echo $r['is_life'] ? 'life' : 'general'; ?>" data-division="<?php echo esc_attr( $r['division'] ); ?>" data-district="<?php echo esc_attr( $r['district'] ); ?>" data-dist-en="<?php echo esc_attr( $r['dist_aliases'] ); ?>" data-service="<?php echo esc_attr( $r['service'] ); ?>" data-search="<?php echo esc_attr( $r['search_blob'] ); ?>">
                    <a class="pks-flt-avatar" href="<?php echo esc_url( $r['link'] ); ?>" aria-label="<?php echo esc_attr( $display_name ); ?>">
                        <?php echo $avatar_html; ?>
                    </a>
                    <div class="pks-flt-body">
                        <span class="pks-flt-serial">সদস্য নং: <?php echo esc_html( $r['mno'] ); ?></span>
                        <h4 class="pks-flt-name">
                            <a class="pks-member-row-link" href="<?php echo esc_url( $r['link'] ); ?>"><?php echo esc_html( $display_name ); ?></a>
                        </h4>
                        <span class="pks-flt-role"><?php echo esc_html( $short_tier ); ?></span>
                        <p class="pks-flt-bio"><?php echo esc_html( $r['employer'] ); ?></p>
                    </div>
                    <div class="pks-flt-bar">
                        <a class="pks-flt-cta" href="<?php echo esc_url( $r['link'] ); ?>">
                            <span>প্রোফাইল দেখুন</span>
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
                        </a>
                    </div>
                </article>
                <?php elseif ( 'executive' === $design ) : ?>
                <?php
                $exec_img_html = $resolve_cutout_avatar( $r['id'], $avatar_html, $display_name, 'pks-exec-cutout-img' );
                $exec_icon_svg = $exec_badge_icons[ $exec_counter % count( $exec_badge_icons ) ];
                ++$exec_counter;
                ?>
                <article class="pks-roster-row pks-card-badge <?php echo $r['is_life'] ? 'is-life' : ''; ?>" data-tier="<?php echo $r['is_life'] ? 'life' : 'general'; ?>" data-division="<?php echo esc_attr( $r['division'] ); ?>" data-district="<?php echo esc_attr( $r['district'] ); ?>" data-dist-en="<?php echo esc_attr( $r['dist_aliases'] ); ?>" data-service="<?php echo esc_attr( $r['service'] ); ?>" data-search="<?php echo esc_attr( $r['search_blob'] ); ?>">
                    <div class="pks-bdg-avatar-wrap">
                        <a class="pks-bdg-avatar" href="<?php echo esc_url( $r['link'] ); ?>" aria-label="<?php echo esc_attr( $display_name ); ?>">
                            <?php echo $exec_img_html; ?>
                        </a>
                        <span class="pks-bdg-ico" aria-hidden="true"><?php echo $exec_icon_svg; ?></span>
                    </div>
                    <h4 class="pks-bdg-name">
                        <a class="pks-member-row-link" href="<?php echo esc_url( $r['link'] ); ?>"><?php echo esc_html( $display_name ); ?></a>
                    </h4>
                    <span class="pks-bdg-role"><?php echo esc_html( $short_tier ); ?></span>
                    <p class="pks-bdg-bio"><?php echo esc_html( $r['employer'] ); ?></p>
                    <a class="pks-bdg-tag" href="<?php echo esc_url( $r['link'] ); ?>">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                        <span>প্রোফাইল দেখুন</span>
                    </a>
                </article>
                <?php else : ?>
                <article class="pks-roster-row pks-card-regional <?php echo $r['is_life'] ? 'is-life' : ''; ?>" data-tier="<?php echo $r['is_life'] ? 'life' : 'general'; ?>" data-division="<?php echo esc_attr( $r['division'] ); ?>" data-district="<?php echo esc_attr( $r['district'] ); ?>" data-dist-en="<?php echo esc_attr( $r['dist_aliases'] ); ?>" data-service="<?php echo esc_attr( $r['service'] ); ?>" data-search="<?php echo esc_attr( $r['search_blob'] ); ?>">
                    <div class="pks-reg-media">
                        <a class="pks-reg-frame" href="<?php echo esc_url( $r['link'] ); ?>" aria-label="<?php echo esc_attr( $display_name ); ?>">
                            <span class="pks-reg-photo"><?php echo $avatar_html; ?></span>
                        </a>
                        <span class="pks-reg-badge"><?php echo esc_html( $short_tier ); ?></span>
                    </div>
                    <div class="pks-reg-body">
                        <h4 class="pks-reg-name">
                            <a class="pks-member-row-link" href="<?php echo esc_url( $r['link'] ); ?>"><?php echo esc_html( $display_name ); ?></a>
                        </h4>
                        <div class="pks-reg-meta">
                            <span class="pks-reg-serial">সদস্য নং: <?php echo esc_html( $r['mno'] ); ?></span>
                            <strong><?php echo esc_html( $r['employer'] ); ?></strong>
                            <span><?php echo esc_html( $r['present_addr'] ); ?></span>
                        </div>
                    </div>
                </article>
                <?php endif; ?>
                <?php
            };

            foreach ( $rows_data as $r ) {
                $render_roster_card( $r );
            }
            ?>
        </div>
        <div class="pks-roster-pagination" data-pks-roster-pager hidden></div>
        <p class="pks-roster-empty" data-pks-roster-empty hidden>কোনো সদস্য খুঁজে পাওয়া যায়নি। অন্য নাম, জেলা বা ফিল্টার চেষ্টা করুন।</p>
    </div>
    <?php
    return ob_get_clean();
} );

function pks_format_hub_member( $mid ) {
    $m_tier  = get_post_meta( $mid, '_pks_member_tier', true ) ?: 'সাধারণ সদস্য';
    $is_life = ( false !== strpos( $m_tier, 'আজীবন' ) || false !== stripos( $m_tier, 'Life' ) );
    $mno     = get_post_meta( $mid, '_pks_member_no', true ) ?: sprintf( 'PWAB-%s-%03d', current_time( 'Y' ), (int) $mid );
    $name_bn = get_post_meta( $mid, '_pks_member_name_bn', true );
    $title   = get_the_title( $mid );
    $emp     = get_post_meta( $mid, '_pks_member_employer', true ) ?: ( get_the_excerpt( $mid ) ?: 'পেনশনার কল্যাণ সমিতি' );
    // Full present address is read only to derive the district internally;
    // it is never returned by this public formatter (REST + SSR cards).
    $addr    = get_post_meta( $mid, '_pks_member_present_addr', true ) ?: '';
    $raw_dist = get_post_meta( $mid, '_pks_member_district', true );
    $dist    = pks_extract_district( $raw_dist, $addr );
    if ( '' === trim( (string) $raw_dist ) && ! in_array( $dist, pks_all_districts_flat(), true ) ) {
        // Address fragment fallback (e.g. postcode) must not be published.
        $dist = 'অন্যান্য';
    }
    $upazila = trim( (string) get_post_meta( $mid, '_pks_member_upazila', true ) );
    // Privacy: keep the legacy 'present_addr' field name so site.js cards
    // keep working, but its value is now only upazila/district, never the
    // member's full present address.
    $public_addr = $upazila ? $upazila . ', ' . $dist : $dist;
    $srv     = get_post_meta( $mid, '_pks_member_service_type', true ) ?: 'Civilian';
    $thumb   = get_the_post_thumbnail_url( $mid, 'medium' );

    $roles      = pks_get_profile_role_badges( $mid );
    $lead_roles = array_values( array_diff( $roles, array( 'নিবন্ধিত সদস্য' ) ) );

    return array(
        'id'           => (int) $mid,
        'mno'          => $mno,
        'name_bn'      => $name_bn ?: $title,
        'name_en'      => ( $name_bn && $title !== $name_bn ) ? $title : '',
        'tier'         => preg_replace( '/\s*\([^)]*\)/u', '', (string) $m_tier ) ?: 'সদস্য',
        'is_life'      => $is_life,
        'roles'        => $lead_roles,
        'employer'     => $emp,
        'present_addr' => $public_addr,
        'district'     => $dist,
        'upazila'      => $upazila,
        'service'      => $srv,
        'link'         => get_permalink( $mid ),
        'avatar_url'   => $thumb ? $thumb : '',
    );
}

function pks_query_district_members( $district, $page = 1, $per_page = 12, $q = '', $tier = '' ) {
    $district = trim( (string) $district );
    $page     = max( 1, (int) $page );
    $per_page = max( 1, min( 100, (int) $per_page ) );
    $q        = trim( (string) $q );
    $tier     = strtolower( trim( (string) $tier ) );

    $meta_query = array( 'relation' => 'AND' );
    if ( '' !== $district ) {
        $meta_query['pks_dist'] = array(
            'relation' => 'OR',
            array(
                'key'     => '_pks_member_district',
                'value'   => $district,
                'compare' => '=',
            ),
            array(
                'key'     => '_pks_member_present_addr',
                'value'   => $district,
                'compare' => 'LIKE',
            ),
        );
    }
    if ( 'life' === $tier ) {
        $meta_query['pks_tier'] = array(
            'relation' => 'OR',
            array(
                'key'     => '_pks_member_tier',
                'value'   => 'আজীবন',
                'compare' => 'LIKE',
            ),
            array(
                'key'     => '_pks_member_tier',
                'value'   => 'Life',
                'compare' => 'LIKE',
            ),
        );
    } elseif ( 'general' === $tier ) {
        $meta_query['pks_tier'] = array(
            'relation' => 'AND',
            array(
                'key'     => '_pks_member_tier',
                'value'   => 'আজীবন',
                'compare' => 'NOT LIKE',
            ),
            array(
                'key'     => '_pks_member_tier',
                'value'   => 'Life',
                'compare' => 'NOT LIKE',
            ),
        );
    }
    if ( '' !== $q ) {
        $meta_query['pks_search'] = array(
            'relation' => 'OR',
            array(
                'key'     => '_pks_member_no',
                'value'   => $q,
                'compare' => 'LIKE',
            ),
            array(
                'key'     => '_pks_member_name_bn',
                'value'   => $q,
                'compare' => 'LIKE',
            ),
            array(
                'key'     => '_pks_member_employer',
                'value'   => $q,
                'compare' => 'LIKE',
            ),
            // Privacy: q must not LIKE-search the full present-address meta,
            // otherwise anyone could probe private addresses via this
            // public REST endpoint. District/upazila remain searchable.
            array(
                'key'     => '_pks_member_district',
                'value'   => $q,
                'compare' => 'LIKE',
            ),
            array(
                'key'     => '_pks_member_upazila',
                'value'   => $q,
                'compare' => 'LIKE',
            ),
        );
    }

    $args = array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => $per_page,
        'paged'          => $page,
        'orderby'        => 'date',
        'order'          => 'DESC',
        'fields'         => 'ids',
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => array( 'member' ),
            ),
        ),
        'meta_query'     => $meta_query,
    );

    $query = new WP_Query( $args );
    if ( '' !== $q && 0 === (int) $query->found_posts ) {
        unset( $args['meta_query']['pks_search'] );
        $args['s'] = $q;
        $query     = new WP_Query( $args );
    }

    $items = array();
    foreach ( $query->posts as $mid ) {
        $items[] = pks_format_hub_member( $mid );
    }

    return array(
        'district'    => $district,
        'total'       => (int) $query->found_posts,
        'page'        => $page,
        'per_page'    => $per_page,
        'total_pages' => max( 1, (int) $query->max_num_pages ),
        'members'     => $items,
    );
}

function pks_compute_member_map_payload() {
    $all_dists = pks_all_districts_flat();
    $cnt_all     = array_fill_keys( $all_dists, 0 );
    $cnt_general = array_fill_keys( $all_dists, 0 );
    $cnt_life    = array_fill_keys( $all_dists, 0 );

    $mem_posts = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => -1,
        'no_found_rows'  => true,
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => array( 'member' ),
            ),
        ),
    ) );

    $tot_all     = count( $mem_posts );
    $tot_general = 0;
    $tot_life    = 0;

    foreach ( $mem_posts as $mp ) {
        $mid       = $mp->ID;
        $meta_dist = trim( (string) get_post_meta( $mid, '_pks_member_district', true ) );
        $meta_addr = trim( (string) get_post_meta( $mid, '_pks_member_present_addr', true ) );
        $tier_raw  = trim( (string) get_post_meta( $mid, '_pks_member_tier', true ) );
        $is_life   = ( false !== mb_stripos( $tier_raw, 'আজীবন' ) || false !== stripos( $tier_raw, 'Life' ) );

        if ( $is_life ) {
            $tot_life++;
        } else {
            $tot_general++;
        }

        $matched = false;
        foreach ( $all_dists as $dn ) {
            if ( $meta_dist === $dn || ( '' !== $meta_addr && false !== mb_stripos( $meta_addr, $dn ) ) ) {
                $cnt_all[ $dn ]++;
                if ( $is_life ) {
                    $cnt_life[ $dn ]++;
                } else {
                    $cnt_general[ $dn ]++;
                }
                $matched = true;
            }
        }
        if ( ! $matched ) {
            $fallback_dn = pks_extract_district( $meta_dist, $meta_addr );
            if ( isset( $cnt_all[ $fallback_dn ] ) ) {
                $cnt_all[ $fallback_dn ]++;
                if ( $is_life ) {
                    $cnt_life[ $fallback_dn ]++;
                } else {
                    $cnt_general[ $fallback_dn ]++;
                }
            }
        }
    }

    return array(
        'counts' => array(
            'all'     => $cnt_all,
            'general' => $cnt_general,
            'life'    => $cnt_life,
        ),
        'totals' => array(
            'all'     => array( 'members' => $tot_all, 'active' => count( array_filter( $cnt_all ) ) ),
            'general' => array( 'members' => $tot_general, 'active' => count( array_filter( $cnt_general ) ) ),
            'life'    => array( 'members' => $tot_life, 'active' => count( array_filter( $cnt_life ) ) ),
        ),
    );
}

add_action( 'rest_api_init', function () {
    register_rest_route(
        'pks/v1',
        '/district-members',
        array(
            'methods'             => 'GET',
            'permission_callback' => '__return_true',
            'callback'            => function ( $request ) {
                $district = sanitize_text_field( (string) $request->get_param( 'district' ) );
                $page     = (int) ( $request->get_param( 'page' ) ?: 1 );
                $per_page = (int) ( $request->get_param( 'per_page' ) ?: 12 );
                $q        = sanitize_text_field( (string) $request->get_param( 'q' ) );
                $tier     = sanitize_text_field( (string) $request->get_param( 'tier' ) );
                $resp     = rest_ensure_response( pks_query_district_members( $district, $page, $per_page, $q, $tier ) );
                $resp->header( 'Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0' );
                return $resp;
            },
        )
    );
    register_rest_route(
        'pks/v1',
        '/member-map-counts',
        array(
            'methods'             => 'GET',
            'permission_callback' => '__return_true',
            'callback'            => function () {
                $resp = rest_ensure_response( pks_compute_member_map_payload() );
                $resp->header( 'Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0' );
                return $resp;
            },
        )
    );
} );

add_shortcode( 'pks_district_hub', function ( $atts = array() ) {
    $atts = shortcode_atts(
        array(
            'mode'           => 'branches',
            'default_tier'   => 'all',
            'show_divisions' => 'no',
            'title'          => '৬৪ জেলা অনুযায়ী জেলা কমিটি',
            'kicker'         => 'সিনিয়র-বান্ধব ৬৪ জেলা ডিরেক্টরি · 64 DISTRICTS',
        ),
        $atts,
        'pks_district_hub'
    );
    $hub_mode        = ( 'members' === strtolower( trim( (string) $atts['mode'] ) ) ) ? 'members' : 'branches';
    $is_members_mode = ( 'members' === $hub_mode );
    $show_divisions  = in_array( strtolower( trim( (string) $atts['show_divisions'] ) ), array( '1', 'true', 'yes', 'on' ), true );
    $def_tier        = in_array( strtolower( trim( (string) $atts['default_tier'] ) ), array( 'all', 'general', 'life' ), true )
        ? strtolower( trim( (string) $atts['default_tier'] ) )
        : 'all';

    $div_map      = pks_district_division_map();
    $dist_aliases = pks_district_en_aliases();
    $coordinators = array();
    $member_cnts  = array();

    $dist_posts = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => -1,
        'no_found_rows'  => true,
        'orderby'        => 'menu_order',
        'order'          => 'ASC',
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => 'district',
            ),
        ),
    ) );
    foreach ( $dist_posts as $dp ) {
        $d_name = pks_extract_district(
            get_post_meta( $dp->ID, '_pks_member_district', true ),
            get_post_meta( $dp->ID, '_pks_member_present_addr', true )
        );
        if ( ! isset( $coordinators[ $d_name ] ) ) {
            $coordinators[ $d_name ] = array();
        }
        $coordinators[ $d_name ][] = array(
            'id'           => $dp->ID,
            'mno'          => get_post_meta( $dp->ID, '_pks_member_no', true ) ?: sprintf( 'PWAB-%s-%03d', current_time( 'Y' ), count( $coordinators ) ),
            'name'         => get_post_meta( $dp->ID, '_pks_member_name_bn', true ) ?: $dp->post_title,
            'tier'         => preg_replace( '/\s*\([^)]*\)/u', '', (string) ( get_post_meta( $dp->ID, '_pks_member_tier', true ) ?: $d_name . ' জেলা' ) ),
            'employer'     => get_post_meta( $dp->ID, '_pks_member_employer', true ) ?: 'পেনশনার কল্যাণ সমিতি',
            // Privacy: coordinator chips are public SSR (all district
            // panels are in the HTML, hidden ones included), so only
            // upazila + district here, never the full present address.
            'present_addr' => ( $coord_upz = trim( (string) get_post_meta( $dp->ID, '_pks_member_upazila', true ) ) ) ? $coord_upz . ', ' . $d_name : $d_name . ' জেলা শাখা',
            'upazila'      => $coord_upz,
            'link'         => get_permalink( $dp->ID ),
            'avatar'       => get_the_post_thumbnail( $dp->ID, 'medium', array( 'class' => 'pks-roster-avatar-img', 'decoding' => 'async' ) ),
        );
    }

    $mem_posts = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => -1,
        'no_found_rows'  => true,
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => array( 'member' ),
            ),
        ),
    ) );
    $all_dist_list = pks_all_districts_flat();
    foreach ( $mem_posts as $mp ) {
        $mid       = $mp->ID;
        $meta_dist = trim( (string) get_post_meta( $mid, '_pks_member_district', true ) );
        $meta_addr = trim( (string) get_post_meta( $mid, '_pks_member_present_addr', true ) );
        $matched   = false;
        foreach ( $all_dist_list as $dn ) {
            if ( $meta_dist === $dn || ( '' !== $meta_addr && false !== mb_stripos( $meta_addr, $dn ) ) ) {
                $member_cnts[ $dn ] = ( $member_cnts[ $dn ] ?? 0 ) + 1;
                $matched            = true;
            }
        }
        if ( ! $matched ) {
            $md                 = pks_extract_district( $meta_dist, $meta_addr );
            $member_cnts[ $md ] = ( $member_cnts[ $md ] ?? 0 ) + 1;
        }
    }

    $total_hub_members = count( $mem_posts );
    $active_dist_cnt   = count( array_filter( $member_cnts ) );
    $coord_cnt         = count( $dist_posts );
    $stat_c1_num       = $is_members_mode ? pks_bn_digits( $total_hub_members ) . ' জন' : '৬৪টি';
    $stat_c1_lbl       = $is_members_mode ? 'মোট নিবন্ধিত সদস্য' : 'মোট জেলা কমিটি';
    $stat_c2_num       = $is_members_mode ? '৬৪টি' : pks_bn_digits( $coord_cnt ) . ' জন';
    $stat_c2_lbl       = $is_members_mode ? 'মোট জেলা' : 'জেলা সমন্বয়ক';
    $stat_c3_num       = $is_members_mode ? pks_bn_digits( $active_dist_cnt ) . 'টি' : pks_bn_digits( $total_hub_members ) . ' জন';
    $stat_c3_lbl       = $is_members_mode ? 'সক্রিয় সদস্যযুক্ত জেলা' : 'মোট নিবন্ধিত সদস্য';

    $uid       = wp_unique_id( 'pks-dhub-' );
    $div_names = array_keys( $div_map );
    $first_div = $div_names[0] ?? 'ঢাকা';
    $first_dst = ( $div_map[ $first_div ][0] ?? 'ঢাকা' );
    $init_res  = pks_query_district_members( $first_dst, 1, 12, '', $def_tier );

    ob_start();
    ?>
    <section id="<?php echo esc_attr( $uid ); ?>" class="pks-dhub alignwide<?php echo $is_members_mode ? ' is-members-mode' : ''; ?><?php echo ! $show_divisions ? ' pks-dhub-no-divisions' : ''; ?>" data-pks-district-hub data-hub-mode="<?php echo esc_attr( $hub_mode ); ?>" data-show-divisions="<?php echo $show_divisions ? '1' : '0'; ?>" data-default-division="<?php echo esc_attr( $show_divisions ? $first_div : 'all' ); ?>" data-default-district="<?php echo esc_attr( $first_dst ); ?>" data-default-tier="<?php echo esc_attr( $def_tier ); ?>" data-stat-c1-num="<?php echo esc_attr( $stat_c1_num ); ?>" data-stat-c1-lbl="<?php echo esc_attr( $stat_c1_lbl ); ?>" data-stat-c2-num="<?php echo esc_attr( $stat_c2_num ); ?>" data-stat-c2-lbl="<?php echo esc_attr( $stat_c2_lbl ); ?>" data-stat-c3-num="<?php echo esc_attr( $stat_c3_num ); ?>" data-stat-c3-lbl="<?php echo esc_attr( $stat_c3_lbl ); ?>" data-rest-url="<?php echo esc_url( rest_url( 'pks/v1/district-members' ) ); ?>" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
        <div class="pks-dhub-head">
            <div class="pks-dhub-title-wrap">
                <span class="pks-roster-kicker"><?php echo esc_html( $atts['kicker'] ); ?></span>
                <h3><?php echo esc_html( $atts['title'] ); ?></h3>
                <p class="pks-dhub-sub">
                    <?php if ( ! $show_divisions ) : ?>
                        <?php if ( $is_members_mode ) : ?>
                            সহজ ধাপে ৬৪ জেলার সদস্য খুঁজুন: <strong>১) জেলা বাছুন অথবা খুঁজুন → ২) নিচে ১২ জন করে ওই জেলার সাধারণ ও আজীবন সদস্য তালিকা দেখুন।</strong>
                        <?php else : ?>
                            সহজ ধাপে ৬৪ জেলা কমিটি খুঁজুন: <strong>১) জেলা বাছুন অথবা খুঁজুন → ২) সমন্বয়ক ও ১২ জন করে সদস্য তালিকা দেখুন।</strong>
                        <?php endif; ?>
                    <?php elseif ( $is_members_mode ) : ?>
                        একসাথে হাজার হাজার সদস্য না দেখিয়ে সহজ ৩ ধাপে ৬৪ জেলার সদস্য খুঁজুন: <strong>১) বিভাগ বাছুন অথবা জেলা লিখুন → ২) জেলায় ক্লিক করুন → ৩) নিচে ১২ জন করে ওই জেলার সাধারণ ও আজীবন সদস্য তালিকা দেখুন।</strong>
                    <?php else : ?>
                        একসাথে ৬৪টি জেলা বা হাজার হাজার সদস্য না দেখিয়ে সহজ ৩ ধাপে খুঁজে নিন: <strong>১) বিভাগ বাছুন অথবা জেলা লিখুন → ২) জেলায় ক্লিক করে সমন্বয়ক দেখুন → ৩) প্রয়োজনে ১২ জন করে সদস্য তালিকা দেখুন।</strong>
                    <?php endif; ?>
                </p>
            </div>
            <div class="pks-dhub-search-wrap">
                <label class="pks-dhub-search-lbl" for="<?php echo esc_attr( $uid ); ?>-q">সরাসরি জেলা খুঁজুন (বাংলা / English):</label>
                <div class="pks-dhub-search-box">
                    <input id="<?php echo esc_attr( $uid ); ?>-q" type="search" class="pks-dhub-search" data-hub-search placeholder="যেমন: কুমিল্লা, বগুড়া, ঢাকা বা Bogura...">
                    <button type="button" class="pks-dhub-clear" data-hub-clear hidden>✕ মুছুন</button>
                </div>
            </div>
        </div>

        <?php if ( $show_divisions ) : ?>
        <div class="pks-dhub-step1">
            <div class="pks-dhub-step-hdr">
                <div class="pks-dhub-hdr-left">
                    <span class="pks-dhub-step-pill">ধাপ ১ · বিভাগ নির্বাচন করুন</span>
                    <span class="pks-dhub-status" data-hub-status>বর্তমানে ঢাকা বিভাগের ১৩টি জেলা দেখানো হচ্ছে</span>
                </div>
            </div>
            <div class="pks-dhub-tabs" role="tablist" aria-label="৮টি বিভাগ ও সব বিভাগ">
                <?php foreach ( $div_map as $div_name => $d_list ) :
                    $is_init = ( $div_name === $first_div );
                    ?>
                    <button type="button" role="tab" class="pks-dhub-tab<?php echo $is_init ? ' is-active' : ''; ?>" data-hub-div="<?php echo esc_attr( $div_name ); ?>" aria-selected="<?php echo $is_init ? 'true' : 'false'; ?>">
                        <strong><?php echo esc_html( $div_name ); ?> বিভাগ</strong>
                        <span><?php echo esc_html( pks_bn_digits( count( $d_list ) ) . ' জেলা' ); ?></span>
                    </button>
                <?php endforeach; ?>
                <button type="button" role="tab" class="pks-dhub-tab is-all-tab" data-hub-div="all" aria-selected="false">
                    <strong>সব বিভাগ দেখুন (৬৪ জেলা)</strong>
                    <span>একসাথে ৮ বিভাগের সব জেলা</span>
                </button>
            </div>
        </div>
        <?php endif; ?>

        <div class="pks-dhub-step2">
            <div class="pks-dhub-step-hdr">
                <span class="pks-dhub-step-pill"><?php echo $show_divisions ? 'ধাপ ২ · আপনার জেলায় ক্লিক করুন' : '৬৪ জেলা · আপনার জেলায় ক্লিক করুন'; ?></span>
                <span class="pks-dhub-hint"><?php echo esc_html( $is_members_mode ? 'যেকোনো জেলায় ক্লিক করলে নিচেই সরাসরি ওই জেলার সাধারণ ও নিবন্ধিত সদস্যদের তালিকা দেখাবে' : 'যেকোনো জেলায় ক্লিক করলে নিচেই সরাসরি ওই জেলার সমন্বয়ক ও সদস্যদের তালিকা দেখাবে' ); ?></span>
            </div>
            <div class="pks-dhub-grid" data-hub-grid>
                <?php foreach ( $div_map as $div_name => $d_list ) :
                    foreach ( $d_list as $d_name ) :
                        $c_list    = $coordinators[ $d_name ] ?? array();
                        $c_cnt     = count( $c_list );
                        $m_cnt     = $member_cnts[ $d_name ] ?? 0;
                        $alias     = $dist_aliases[ $d_name ] ?? '';
                        $is_hidden = $show_divisions && ( $div_name !== $first_div );
                        $is_sel    = ( $d_name === $first_dst );
                        $tile_cls  = 'pks-dhub-tile' . ( $is_sel ? ' is-selected' : '' ) . ( $c_cnt > 0 ? ' has-coord' : '' ) . ( $m_cnt > 0 ? ' has-members' : '' );
                        ?>
                        <button type="button" class="<?php echo esc_attr( $tile_cls ); ?>" data-hub-dist="<?php echo esc_attr( $d_name ); ?>"<?php echo $show_divisions ? ' data-div="' . esc_attr( $div_name ) . '"' : ''; ?> data-en="<?php echo esc_attr( $alias ); ?>"<?php echo $is_hidden ? ' hidden' : ''; ?>>
                            <span class="pks-dhub-tile-top">
                                <strong class="pks-dhub-tile-name"><?php echo esc_html( $d_name ); ?> জেলা</strong>
                                <?php if ( $show_divisions ) : ?>
                                    <span class="pks-dhub-tile-div"><?php echo esc_html( $div_name ); ?></span>
                                <?php endif; ?>
                            </span>
                            <span class="pks-dhub-tile-meta">
                                <?php if ( $is_members_mode ) : ?>
                                    <span class="pks-dhub-badge<?php echo $m_cnt > 0 ? ' is-active' : ''; ?>"><?php echo $m_cnt > 0 ? 'সদস্য সক্রিয়' : 'নিবন্ধন উন্মুক্ত'; ?></span>
                                    <span class="pks-dhub-mcount">সদস্য: <?php echo esc_html( pks_bn_digits( $m_cnt ) ); ?> জন</span>
                                <?php else : ?>
                                    <?php if ( $c_cnt > 0 ) : ?>
                                        <span class="pks-dhub-badge is-active">সমন্বয়ক: <?php echo esc_html( pks_bn_digits( $c_cnt ) ); ?> জন</span>
                                    <?php else : ?>
                                        <span class="pks-dhub-badge">শাখা ডেস্ক সক্রিয়</span>
                                    <?php endif; ?>
                                    <span class="pks-dhub-mcount">সদস্য: <?php echo esc_html( pks_bn_digits( $m_cnt ) ); ?> জন</span>
                                <?php endif; ?>
                            </span>
                        </button>
                        <?php
                    endforeach;
                endforeach; ?>
            </div>
            <p class="pks-dhub-empty" data-hub-empty hidden><?php echo $show_divisions ? 'এই নামে কোনো জেলা পাওয়া যায়নি। অন্য বানান বা ওপরের বিভাগ বাটনে চেষ্টা করুন।' : 'এই নামে কোনো জেলা পাওয়া যায়নি। অন্য বানানে চেষ্টা করুন।'; ?></p>
        </div>

        <div class="pks-dhub-step3" data-hub-spotlight>
            <div class="pks-dhub-spot-hdr">
                <div>
                    <span class="pks-dhub-step-pill is-red"><?php echo esc_html( $show_divisions ? ( $is_members_mode ? 'ধাপ ৩ · নির্বাচিত জেলার সদস্য ডিরেক্টরি' : 'ধাপ ৩ · নির্বাচিত জেলা ড্যাশবোর্ড' ) : ( $is_members_mode ? 'নির্বাচিত জেলার সদস্য ডিরেক্টরি' : 'নির্বাচিত জেলা ড্যাশবোর্ড' ) ); ?></span>
                    <h4 class="pks-dhub-spot-title" data-spot-title><?php echo esc_html( $is_members_mode ? $first_dst . ' জেলার সদস্য তালিকা' : $first_dst . ' জেলা কমিটি ও সদস্য তথ্য' ); ?></h4>
                    <p class="pks-dhub-spot-sub" data-spot-sub><?php echo esc_html( $show_divisions ? ( $is_members_mode ? $first_div . ' বিভাগ · নিবন্ধিত সদস্য: ' . pks_bn_digits( $init_res['total'] ) . ' জন' : $first_div . ' বিভাগ · দায়িত্বশীল সমন্বয়ক ও সাধারণ সদস্য পোর্টাল' ) : ( $is_members_mode ? 'নিবন্ধিত সদস্য: ' . pks_bn_digits( $init_res['total'] ) . ' জন' : 'দায়িত্বশীল সমন্বয়ক ও সাধারণ সদস্য পোর্টাল' ) ); ?></p>
                </div>
                <div class="pks-dhub-spot-actions">
                    <a class="pks-dhub-btn is-primary" data-spot-members-link href="<?php echo esc_url( ( $is_members_mode ? '/branches/?district=' : '/general-members/?district=' ) . rawurlencode( $first_dst ) ); ?>">
                        <span data-spot-members-lbl><?php echo esc_html( $is_members_mode ? $first_dst . ' জেলার সমন্বয়ক ও কমিটি দেখুন →' : $first_dst . ' জেলার সদস্য তালিকা দেখুন →' ); ?></span>
                    </a>
                    <a class="pks-dhub-btn is-outline" data-spot-apply-link href="<?php echo esc_url( '/membership/?district=' . rawurlencode( $first_dst ) ); ?>">এই জেলায় নতুন সদস্য আবেদন</a>
                </div>
            </div>

            <div class="pks-dhub-spot-body">
                <?php if ( ! $is_members_mode ) : ?>
                <?php foreach ( $div_map as $div_name => $d_list ) :
                    foreach ( $d_list as $d_name ) :
                        $c_list    = $coordinators[ $d_name ] ?? array();
                        $m_cnt     = $member_cnts[ $d_name ] ?? 0;
                        $is_active = ( $d_name === $first_dst );
                        if ( empty( $c_list ) ) {
                            continue;
                        }
                        ?>
                        <div class="pks-dhub-coord-panel" data-hub-coord-panel="<?php echo esc_attr( $d_name ); ?>"<?php echo $is_active ? '' : ' hidden'; ?>>
                            <div class="pks-dhub-lead-bar">
                                <div class="pks-dhub-lead-label">
                                    <strong>জেলা সমন্বয়ক ও নেতৃত্ব</strong>
                                    <span><?php echo esc_html( count( $c_list ) > 1 ? pks_bn_digits( count( $c_list ) ) . ' জন দায়িত্বশীল' : 'প্রধান জেলা সমন্বয়ক' ); ?></span>
                                </div>
                                <div class="pks-dhub-lead-strip">
                                    <?php foreach ( $c_list as $c ) :
                                        $c_init = mb_substr( $c['name'], 0, 1 );
                                        $c_ava  = $c['avatar'] ? $c['avatar'] : '<span class="pks-roster-initials">' . esc_html( $c_init ) . '</span>';
                                        ?>
                                        <a class="pks-dhub-lead-chip" href="<?php echo esc_url( $c['link'] ); ?>">
                                            <span class="pks-dhub-lead-ava"><?php echo $c_ava; ?></span>
                                            <span class="pks-dhub-lead-info">
                                                <strong><?php echo esc_html( $c['name'] ); ?></strong>
                                                <span><?php echo esc_html( $c['tier'] . ' · সদস্য নং: ' . $c['mno'] ); ?></span>
                                                <em><?php echo esc_html( $c['employer'] . ' · ' . $c['present_addr'] ); ?></em>
                                            </span>
                                        </a>
                                    <?php endforeach; ?>
                                </div>
                            </div>
                        </div>
                        <?php
                    endforeach;
                endforeach; ?>
                <?php endif; ?>

                <div class="pks-dhub-members-block" data-hub-members-wrap>
                    <div class="pks-dhub-members-head">
                        <div>
                            <h5 class="pks-dhub-subhead" data-hub-mem-title><?php echo esc_html( $first_dst . ' জেলার নিবন্ধিত সদস্যবৃন্দ (' . pks_bn_digits( $init_res['total'] ) . ' জন)' ); ?></h5>
                            <p class="pks-dhub-mem-note" data-hub-mem-note>শত শত সদস্যের ভিড় এড়াতে প্রতি পাতায় ১২ জন করে সরাসরি সার্ভার থেকে লোড হচ্ছে।</p>
                        </div>
                        <div class="pks-dhub-mem-tools">
                            <div class="pks-dhub-tier-pills" role="group" aria-label="সদস্য ধরন ফিল্টার">
                                <button type="button" class="pks-dhub-tier<?php echo 'all' === $def_tier ? ' is-active' : ''; ?>" data-hub-tier="all" aria-pressed="<?php echo 'all' === $def_tier ? 'true' : 'false'; ?>">সকল</button>
                                <button type="button" class="pks-dhub-tier is-green<?php echo 'general' === $def_tier ? ' is-active' : ''; ?>" data-hub-tier="general" aria-pressed="<?php echo 'general' === $def_tier ? 'true' : 'false'; ?>">সাধারণ সদস্য</button>
                                <button type="button" class="pks-dhub-tier is-red<?php echo 'life' === $def_tier ? ' is-active' : ''; ?>" data-hub-tier="life" aria-pressed="<?php echo 'life' === $def_tier ? 'true' : 'false'; ?>">আজীবন</button>
                            </div>
                            <input type="search" class="pks-dhub-mem-search" data-hub-mem-search placeholder="নাম বা সদস্য নং খুঁজুন..." aria-label="জেলার সদস্য খুঁজুন">
                        </div>
                    </div>

                    <div class="pks-dhub-members-grid" data-hub-mem-grid>
                        <?php foreach ( $init_res['members'] as $mem ) :
                            $m_init = mb_substr( $mem['name_bn'], 0, 1 );
                            ?>
                            <article class="pks-card-general <?php echo $mem['is_life'] ? 'is-life' : 'is-general'; ?>">
                                <div class="pks-g-media">
                                    <a class="pks-g-photo" href="<?php echo esc_url( $mem['link'] ); ?>" aria-label="<?php echo esc_attr( $mem['name_bn'] ); ?>">
                                        <?php if ( $mem['avatar_url'] ) : ?>
                                            <img class="pks-roster-avatar-img" src="<?php echo esc_url( $mem['avatar_url'] ); ?>" alt="<?php echo esc_attr( $mem['name_bn'] ); ?>" decoding="async">
                                        <?php else : ?>
                                            <span class="pks-roster-initials"><?php echo esc_html( $m_init ); ?></span>
                                        <?php endif; ?>
                                    </a>
                                    <span class="pks-g-ribbon <?php echo $mem['is_life'] ? 'is-life' : ''; ?>"><?php echo esc_html( $mem['tier'] ); ?></span>
                                </div>
                                <div class="pks-g-body">
                                    <h4 class="pks-g-name">
                                        <a class="pks-member-row-link" href="<?php echo esc_url( $mem['link'] ); ?>"><?php echo esc_html( $mem['name_bn'] ); ?></a>
                                    </h4>
                                    <?php if ( $mem['name_en'] ) : ?>
                                        <div class="pks-g-en"><?php echo esc_html( $mem['name_en'] ); ?></div>
                                    <?php endif; ?>
                                    <?php if ( ! empty( $mem['roles'] ) ) : ?>
                                        <div class="pks-card-roles">
                                            <?php foreach ( array_slice( $mem['roles'], 0, 2 ) as $rl ) : ?>
                                                <span class="pks-role-pill"><?php echo esc_html( $rl ); ?></span>
                                            <?php endforeach; ?>
                                        </div>
                                    <?php endif; ?>
                                    <p class="pks-g-bio"><?php echo esc_html( $mem['employer'] ); ?><?php echo $mem['present_addr'] ? ' · ' . esc_html( $mem['present_addr'] ) : ''; ?></p>
                                    <ul class="pks-g-meta">
                                        <li>
                                            <span class="pks-g-ico" aria-hidden="true">
                                                <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M15 8h2M15 12h2M7 16h10"/></svg>
                                            </span>
                                            <span><?php echo esc_html( 'সদস্য নং: ' . $mem['mno'] ); ?></span>
                                        </li>
                                        <li>
                                            <span class="pks-g-ico" aria-hidden="true">
                                                <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
                                            </span>
                                            <span><?php echo esc_html( $first_dst . ' · ' . $mem['service'] ); ?></span>
                                        </li>
                                    </ul>
                                </div>
                            </article>
                        <?php endforeach; ?>
                    </div>
                    <?php
                    $init_total = (int) $init_res['total'];
                    $init_pages = (int) $init_res['total_pages'];
                    ?>
                    <div class="pks-roster-pagination" data-hub-mem-pager<?php echo $init_pages > 1 ? '' : ' hidden'; ?>>
                        <?php if ( $init_pages > 1 ) : ?>
                            <button type="button" class="pks-page-btn" data-hub-mpage="0" disabled>‹ পূর্ববর্তী</button>
                            <div class="pks-page-nums">
                                <?php for ( $ip = 1; $ip <= $init_pages; $ip++ ) : ?>
                                    <button type="button" class="pks-page-btn<?php echo 1 === $ip ? ' is-active' : ''; ?>" data-hub-mpage="<?php echo esc_attr( $ip ); ?>"><?php echo esc_html( pks_bn_digits( $ip ) ); ?></button>
                                <?php endfor; ?>
                            </div>
                            <button type="button" class="pks-page-btn" data-hub-mpage="2">পরবর্তী ›</button>
                            <span class="pks-page-summary">দেখানো হচ্ছে ১–<?php echo esc_html( pks_bn_digits( min( 12, $init_total ) ) ); ?> / মোট <?php echo esc_html( pks_bn_digits( $init_total ) ); ?> জন</span>
                        <?php endif; ?>
                    </div>
                    <div class="pks-dhub-empty-coord" data-hub-mem-empty <?php echo ! empty( $init_res['members'] ) ? 'hidden' : ''; ?>>
                        <strong data-hub-empty-title><?php echo esc_html( $first_dst . ' জেলায় কোনো সদস্য পাওয়া যায়নি' ); ?></strong>
                        <p>WordPress ড্যাশবোর্ড থেকে অথবা <a data-hub-empty-apply href="<?php echo esc_url( '/membership/?district=' . rawurlencode( $first_dst ) ); ?>">সদস্য আবেদন ফর্মের</a> মাধ্যমে এই জেলায় সদস্য যুক্ত করলে এখানে স্বয়ংক্রিয়ভাবে ১২ জন করে তালিকা প্রদর্শিত হবে।</p>
                    </div>
                </div>
            </div>
        </div>
    </section>
    <?php
    return ob_get_clean();
} );

add_shortcode( 'pks_upazila_hub', function ( $atts = array() ) {
    $atts = shortcode_atts(
        array(
            'title'  => 'বাংলাদেশের ৪৯৫টি উপজেলা কমিটি',
            'kicker' => 'উপজেলা পর্যায়ের নেটওয়ার্ক · ৪৯৫ উপজেলা',
        ),
        $atts,
        'pks_upazila_hub'
    );

    $upazilas    = pks_all_upazilas_list();
    $total_cnt   = count( $upazilas );
    $upz_members = array();
    $matched_ids = array();

    $mem_posts = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => -1,
        'no_found_rows'  => true,
        'orderby'        => 'date',
        'order'          => 'DESC',
        'fields'         => 'ids',
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => array_keys( pks_member_group_catalog() ),
            ),
        ),
    ) );
    $post_cache = array();
    foreach ( $mem_posts as $mpid ) {
        $raw_upz  = trim( (string) get_post_meta( $mpid, '_pks_member_upazila', true ) );
        $raw_dist = trim( (string) get_post_meta( $mpid, '_pks_member_district', true ) );
        $resolved = pks_resolve_upazila_entry( $raw_upz, $raw_dist );
        $post_cache[ $mpid ] = array(
            'upazila' => $resolved['bn'],
            'dist'    => $resolved['dist'] ?: $raw_dist,
            'addr'    => trim( (string) get_post_meta( $mpid, '_pks_member_present_addr', true ) ),
            'data'    => null,
        );
    }

    foreach ( $upazilas as $idx => $upz ) {
        $u_id   = (string) ( $upz['id'] ?? $idx );
        $u_bn   = (string) ( $upz['bn'] ?? '' );
        $u_dist = (string) ( $upz['dist'] ?? '' );
        if ( '' === $u_bn ) {
            continue;
        }
        foreach ( $post_cache as $mpid => &$pc ) {
            $hit = false;
            if ( '' !== $pc['upazila'] ) {
                if ( $pc['upazila'] === $u_bn && ( '' === $pc['dist'] || '' === $u_dist || $pc['dist'] === $u_dist ) ) {
                    $hit = true;
                }
            } elseif ( '' !== $pc['addr'] && false !== mb_stripos( $pc['addr'], $u_bn ) ) {
                if ( '' === $u_dist || $pc['dist'] === $u_dist || false !== mb_stripos( $pc['addr'], $u_dist ) ) {
                    $hit = true;
                }
            }
            if ( $hit ) {
                if ( null === $pc['data'] ) {
                    $pc['data'] = pks_format_hub_member( $mpid );
                }
                if ( ! isset( $upz_members[ $u_id ] ) ) {
                    $upz_members[ $u_id ] = array();
                }
                $upz_members[ $u_id ][] = $pc['data'];
                $matched_ids[ $mpid ]   = true;
            }
        }
        unset( $pc );
    }

    $active_upz_cnt    = count( $upz_members );
    $upz_members_total = count( $matched_ids );
    $first_upz         = $upazilas[0] ?? array( 'id' => '1', 'bn' => 'কেরাণীগঞ্জ', 'en' => 'Keraniganj' );
    $first_id          = (string) ( $first_upz['id'] ?? '1' );
    $first_bn          = (string) ( $first_upz['bn'] ?? 'কেরাণীগঞ্জ' );
    $first_cnt         = isset( $upz_members[ $first_id ] ) ? count( $upz_members[ $first_id ] ) : 0;
    $first_members     = $upz_members[ $first_id ] ?? array();
    $uid               = wp_unique_id( 'pks-uhub-' );

    ob_start();
    ?>
    <section id="<?php echo esc_attr( $uid ); ?>" class="pks-dhub pks-uhub pks-dhub-no-divisions alignwide" data-pks-upazila-hub data-default-upazila-id="<?php echo esc_attr( $first_id ); ?>" data-default-upazila-bn="<?php echo esc_attr( $first_bn ); ?>" data-stat-c1-num="<?php echo esc_attr( pks_bn_digits( $total_cnt ) . 'টি' ); ?>" data-stat-c1-lbl="মোট উপজেলা" data-stat-c2-num="<?php echo esc_attr( pks_bn_digits( $active_upz_cnt ) . 'টি' ); ?>" data-stat-c2-lbl="সক্রিয় সদস্যযুক্ত উপজেলা" data-stat-c3-num="<?php echo esc_attr( pks_bn_digits( $upz_members_total ) . ' জন' ); ?>" data-stat-c3-lbl="উপজেলা পর্যায়ের সদস্য" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
        <div class="pks-dhub-head">
            <div class="pks-dhub-title-wrap">
                <span class="pks-roster-kicker"><?php echo esc_html( $atts['kicker'] ); ?></span>
                <h3><?php echo esc_html( $atts['title'] ); ?></h3>
                <p class="pks-dhub-sub">বাংলাদেশের সকল <strong><?php echo esc_html( pks_bn_digits( $total_cnt ) ); ?>টি উপজেলার</strong> তালিকা: নিচের স্ক্রলযোগ্য বক্স থেকে বা সার্চ বক্সে নাম লিখে আপনার উপজেলা বেছে নিন।</p>
            </div>
            <div class="pks-dhub-search-wrap">
                <label class="pks-dhub-search-lbl" for="<?php echo esc_attr( $uid ); ?>-q">সরাসরি উপজেলা খুঁজুন (বাংলা / English):</label>
                <div class="pks-dhub-search-box">
                    <input id="<?php echo esc_attr( $uid ); ?>-q" type="search" class="pks-dhub-search" data-uhub-search placeholder="যেমন: সাভার, দোহার, মানিকগঞ্জ সদর বা Savar...">
                    <button type="button" class="pks-dhub-clear" data-uhub-clear hidden>✕ মুছুন</button>
                </div>
            </div>
        </div>

        <div class="pks-uhub-toolbar">
            <span class="pks-dhub-status" data-uhub-status>সারা দেশের মোট <?php echo esc_html( pks_bn_digits( $total_cnt ) ); ?>টি উপজেলা দেখানো হচ্ছে</span>
            <span class="pks-uhub-scroll-hint">বক্সের ভেতর স্ক্রল করুন ↕</span>
        </div>

        <div class="pks-uhub-scrollbox" role="region" aria-label="বাংলাদেশের উপজেলাসমূহের স্ক্রলযোগ্য তালিকা">
            <div class="pks-dhub-grid pks-uhub-grid" data-uhub-grid>
                <?php foreach ( $upazilas as $idx => $upz ) :
                    $u_id  = (string) ( $upz['id'] ?? $idx );
                    $u_bn  = (string) ( $upz['bn'] ?? '' );
                    $u_en  = (string) ( $upz['en'] ?? '' );
                    $u_cnt = isset( $upz_members[ $u_id ] ) ? count( $upz_members[ $u_id ] ) : 0;
                    $is_on = ( $u_id === $first_id );
                    ?>
                    <button type="button" class="pks-dhub-tile pks-uhub-tile<?php echo $is_on ? ' is-selected' : ''; ?><?php echo $u_cnt > 0 ? ' has-members' : ''; ?>" data-hub-upz-id="<?php echo esc_attr( $u_id ); ?>" data-upz-bn="<?php echo esc_attr( $u_bn ); ?>" data-upz-en="<?php echo esc_attr( $u_en ); ?>" data-upz-mcount="<?php echo esc_attr( (string) $u_cnt ); ?>" aria-pressed="<?php echo $is_on ? 'true' : 'false'; ?>">
                        <span class="pks-dhub-tile-top">
                            <strong class="pks-dhub-tile-name"><?php echo esc_html( $u_bn ); ?> উপজেলা</strong>
                        </span>
                        <span class="pks-dhub-tile-meta">
                            <span class="pks-dhub-badge<?php echo $u_cnt > 0 ? ' is-active' : ''; ?>"><?php echo $u_cnt > 0 ? 'সদস্য সক্রিয়' : 'উপজেলা শাখা'; ?></span>
                            <span class="pks-dhub-mcount">সদস্য: <?php echo esc_html( pks_bn_digits( $u_cnt ) ); ?> জন</span>
                        </span>
                    </button>
                <?php endforeach; ?>
            </div>
            <p class="pks-dhub-empty" data-uhub-empty hidden>এই নামে কোনো উপজেলা পাওয়া যায়নি। অন্য বানানে চেষ্টা করুন।</p>
        </div>

        <script type="application/json" data-uhub-members-json><?php echo wp_json_encode( $upz_members, JSON_UNESCAPED_UNICODE ); ?></script>

        <div class="pks-dhub-step3" data-uhub-spotlight>
            <div class="pks-dhub-spot-hdr">
                <div>
                    <span class="pks-dhub-step-pill is-red">নির্বাচিত উপজেলা ড্যাশবোর্ড</span>
                    <h4 class="pks-dhub-spot-title" data-uhub-spot-title><?php echo esc_html( $first_bn . ' উপজেলা কমিটি' ); ?></h4>
                    <p class="pks-dhub-spot-sub" data-uhub-spot-sub><?php echo esc_html( 'নিবন্ধিত সদস্য: ' . pks_bn_digits( $first_cnt ) . ' জন · উপজেলা পর্যায়ের সমন্বয় ও সদস্য সহায়তা পোর্টাল' ); ?></p>
                </div>
                <div class="pks-dhub-spot-actions">
                    <a class="pks-dhub-btn is-primary" data-uhub-apply-link href="<?php echo esc_url( '/membership/?upazila=' . rawurlencode( $first_bn ) ); ?>">এই উপজেলায় নতুন সদস্য আবেদন</a>
                    <a class="pks-dhub-btn is-outline" href="/contact/">যোগাযোগ করুন</a>
                </div>
            </div>
            <div class="pks-dhub-spot-body">
                <div class="pks-dhub-members-block">
                    <div class="pks-dhub-members-head">
                        <div>
                            <h5 class="pks-dhub-subhead" data-uhub-mem-title><?php echo esc_html( $first_bn . ' উপজেলার নিবন্ধিত সদস্যবৃন্দ (' . pks_bn_digits( $first_cnt ) . ' জন)' ); ?></h5>
                        </div>
                    </div>
                    <div class="pks-dhub-members-grid" data-uhub-mem-grid<?php echo empty( $first_members ) ? ' hidden' : ''; ?>>
                        <?php foreach ( $first_members as $mem ) :
                            $m_init = mb_substr( $mem['name_bn'], 0, 1 );
                            ?>
                            <article class="pks-card-general <?php echo $mem['is_life'] ? 'is-life' : 'is-general'; ?>">
                                <div class="pks-g-media">
                                    <a class="pks-g-photo" href="<?php echo esc_url( $mem['link'] ); ?>" aria-label="<?php echo esc_attr( $mem['name_bn'] ); ?>">
                                        <?php if ( $mem['avatar_url'] ) : ?>
                                            <img class="pks-roster-avatar-img" src="<?php echo esc_url( $mem['avatar_url'] ); ?>" alt="<?php echo esc_attr( $mem['name_bn'] ); ?>" decoding="async">
                                        <?php else : ?>
                                            <span class="pks-roster-initials"><?php echo esc_html( $m_init ); ?></span>
                                        <?php endif; ?>
                                    </a>
                                    <span class="pks-g-ribbon <?php echo $mem['is_life'] ? 'is-life' : ''; ?>"><?php echo esc_html( $mem['tier'] ); ?></span>
                                </div>
                                <div class="pks-g-body">
                                    <h4 class="pks-g-name">
                                        <a class="pks-member-row-link" href="<?php echo esc_url( $mem['link'] ); ?>"><?php echo esc_html( $mem['name_bn'] ); ?></a>
                                    </h4>
                                    <?php if ( $mem['name_en'] ) : ?>
                                        <div class="pks-g-en"><?php echo esc_html( $mem['name_en'] ); ?></div>
                                    <?php endif; ?>
                                    <p class="pks-g-bio"><?php echo esc_html( $mem['employer'] ); ?><?php echo $mem['present_addr'] ? ' · ' . esc_html( $mem['present_addr'] ) : ''; ?></p>
                                    <ul class="pks-g-meta">
                                        <li><span><?php echo esc_html( 'সদস্য নং: ' . $mem['mno'] ); ?></span></li>
                                    </ul>
                                </div>
                            </article>
                        <?php endforeach; ?>
                    </div>
                    <div class="pks-dhub-empty-coord" data-uhub-mem-empty<?php echo ! empty( $first_members ) ? ' hidden' : ''; ?>>
                        <strong data-uhub-note-title><?php echo esc_html( $first_bn . ' উপজেলায় এখনো কোনো নিবন্ধিত সদস্য নেই (০ জন)' ); ?></strong>
                        <p>এই উপজেলার পেনশনারগণ উপরের আবেদন বাটন থেকে সরাসরি সদস্য নিবন্ধন করতে পারবেন।</p>
                    </div>
                </div>
            </div>
        </div>
    </section>
    <?php
    return ob_get_clean();
} );

add_shortcode( 'pks_member_map', function ( $atts = array() ) {
    $atts = shortcode_atts(
        array(
            'default_district' => 'ঢাকা',
            'title'            => 'বাংলাদেশ সদস্য মানচিত্র (৬৪ জেলা)',
            'kicker'           => 'লাইভ ৩ডি বাংলাদেশ ম্যাপ · ৬৪ জেলা',
        ),
        $atts,
        'pks_member_map'
    );

    static $map_geo_cache = null;
    if ( null === $map_geo_cache ) {
        // Simplified geometry (Douglas-Peucker, ~85% smaller inline SVG);
        // fall back to the full-precision file if the min copy is absent,
        // unreadable, or fails to decode into usable district geometry.
        $map_geo_cache = array( 'viewBox' => '0 0 560 740', 'districts' => array() );
        foreach ( array( 'bd-districts-map.min.json', 'bd-districts-map.json' ) as $geo_file ) {
            $geo_path = plugin_dir_path( __FILE__ ) . $geo_file;
            if ( ! file_exists( $geo_path ) ) {
                continue;
            }
            $decoded = json_decode( (string) file_get_contents( $geo_path ), true );
            if ( is_array( $decoded ) && ! empty( $decoded['districts'] ) ) {
                $map_geo_cache = $decoded;
                break;
            }
        }
    }

    $districts_geo = $map_geo_cache['districts'];
    $geo_w         = (float) ( $map_geo_cache['width'] ?? 1120 );
    $geo_h         = (float) ( $map_geo_cache['height'] ?? 1480 );
    $view_box      = (string) ( $map_geo_cache['viewBox'] ?? '0 0 1120 1480' );
    $dist_aliases  = pks_district_en_aliases();

    $map_payload        = pks_compute_member_map_payload();
    $cnt_all            = $map_payload['counts']['all'];
    $tot_all            = (int) $map_payload['totals']['all']['members'];
    $tot_general        = (int) $map_payload['totals']['general']['members'];
    $tot_life           = (int) $map_payload['totals']['life']['members'];
    $active_all_cnt     = (int) $map_payload['totals']['all']['active'];

    $url_dist           = isset( $_GET['district'] ) ? sanitize_text_field( wp_unslash( $_GET['district'] ) ) : '';
    $def_dist           = ( $url_dist && isset( $cnt_all[ $url_dist ] ) ) ? $url_dist : (string) $atts['default_district'];
    if ( ! isset( $cnt_all[ $def_dist ] ) ) {
        $def_dist = 'ঢাকা';
    }
    $init_res  = pks_query_district_members( $def_dist, 1, 50, '', 'all' );
    $uid       = wp_unique_id( 'pks-mmap-' );
    $user_svg  = '<svg class="pks-mmap-user-ico" width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 12a4.5 4.5 0 1 0-4.5-4.5A4.5 4.5 0 0 0 12 12Zm0 2.25c-4.14 0-7.5 2.01-7.5 4.5V20a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-1.25c0-2.49-3.36-4.5-7.5-4.5Z"/></svg>';

    ob_start();
    ?>
    <section id="<?php echo esc_attr( $uid ); ?>" class="pks-mmap is-3d alignwide" data-pks-member-map data-default-district="<?php echo esc_attr( $def_dist ); ?>" data-ssr-district="<?php echo esc_attr( $def_dist ); ?>" data-rest-url="<?php echo esc_url( rest_url( 'pks/v1/district-members' ) ); ?>" data-counts-url="<?php echo esc_url( rest_url( 'pks/v1/member-map-counts' ) ); ?>" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
        <div class="pks-mmap-header">
            <div class="pks-mmap-brand">
                <span class="pks-mmap-kicker"><?php echo esc_html( $atts['kicker'] ); ?></span>
                <h2 class="pks-mmap-title"><?php echo esc_html( $atts['title'] ); ?></h2>
                <p class="pks-mmap-sub">বাংলাদেশের ৬৪ জেলার জীবন্ত সদস্য মানচিত্র — যেকোনো জেলায় মাউস রাখলে সদস্য সংখ্যা দেখাবে এবং ক্লিক করলে ডান পাশে ওই জেলার সদস্যদের তালিকা খুলবে।</p>
            </div>
            <div class="pks-mmap-hud-right">
                <div class="pks-mmap-kpis">
                    <div class="pks-mmap-kpi">
                        <strong data-mmap-kpi-members><?php echo esc_html( pks_bn_digits( $tot_all ) ); ?> জন</strong>
                        <span>মোট নিবন্ধিত সদস্য</span>
                    </div>
                    <div class="pks-mmap-kpi is-green">
                        <strong data-mmap-kpi-active><?php echo esc_html( pks_bn_digits( $active_all_cnt ) ); ?> / ৬৪</strong>
                        <span>সক্রিয় জেলা</span>
                    </div>
                </div>
                <div class="pks-mmap-toolbar-row">
                    <div class="pks-mmap-tier-group" role="group" aria-label="সদস্য ধরন অনুযায়ী ম্যাপ ফিল্টার">
                        <button type="button" class="pks-mmap-tier-btn is-active" data-mmap-tier="all" aria-pressed="true">সকল (<?php echo esc_html( pks_bn_digits( $tot_all ) ); ?>)</button>
                        <button type="button" class="pks-mmap-tier-btn" data-mmap-tier="general" aria-pressed="false">সাধারণ (<?php echo esc_html( pks_bn_digits( $tot_general ) ); ?>)</button>
                        <button type="button" class="pks-mmap-tier-btn" data-mmap-tier="life" aria-pressed="false">আজীবন (<?php echo esc_html( pks_bn_digits( $tot_life ) ); ?>)</button>
                    </div>
                    <div class="pks-mmap-search-wrap">
                        <input type="search" class="pks-mmap-search" data-mmap-search placeholder="ম্যাপে জেলা খুঁজুন (যেমন: ঢাকা, Cumilla)..." aria-label="ম্যাপে জেলা খুঁজুন">
                    </div>
                </div>
            </div>
        </div>

        <div class="pks-mmap-workspace">
            <div class="pks-mmap-stage" data-mmap-stage>
                <div class="pks-mmap-stage-glow" aria-hidden="true"></div>
                <div class="pks-mmap-top-controls">
                    <button type="button" class="pks-mmap-ctrl-pill is-active" data-mmap-toggle-3d aria-pressed="true">৩ডি ভিউ</button>
                </div>

                <div class="pks-mmap-viewport" data-mmap-viewport>
                    <div class="pks-mmap-plane" data-mmap-plane>
                        <svg class="pks-mmap-svg" data-mmap-svg data-geo-w="<?php echo esc_attr( (string) $geo_w ); ?>" data-geo-h="<?php echo esc_attr( (string) $geo_h ); ?>" viewBox="<?php echo esc_attr( $view_box ); ?>" role="img" aria-label="বাংলাদেশের ৬৪ জেলার ইন্টারেক্টিভ ৩ডি মানচিত্র">
                            <defs>
                                <filter id="<?php echo esc_attr( $uid ); ?>-shadow" x="-15%" y="-15%" width="135%" height="135%">
                                    <feDropShadow dx="0" dy="44" stdDeviation="24" flood-color="#000000" flood-opacity="0.62" />
                                </filter>
                                <linearGradient id="<?php echo esc_attr( $uid ); ?>-river-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                                    <stop offset="0%" stop-color="#38BDF8" />
                                    <stop offset="50%" stop-color="#0EA5E9" />
                                    <stop offset="100%" stop-color="#0284C7" />
                                </linearGradient>
                                <g id="<?php echo esc_attr( $uid ); ?>-extrude-base">
                                    <?php foreach ( $districts_geo as $dg ) : ?>
                                        <path d="<?php echo esc_attr( $dg['d'] ); ?>" />
                                    <?php endforeach; ?>
                                </g>
                            </defs>
                            <g data-mmap-tilt transform="translate(<?php echo esc_attr( (string) ( $geo_w * 0.5 ) ); ?>, <?php echo esc_attr( (string) ( $geo_h * 0.5 ) ); ?>) scale(1, 0.92) skewX(-2.5) translate(<?php echo esc_attr( (string) ( -$geo_w * 0.5 ) ); ?>, <?php echo esc_attr( (string) ( -$geo_h * 0.5 ) ); ?>)">
                                <use href="#<?php echo esc_attr( $uid ); ?>-extrude-base" class="pks-mmap-extrude-layer is-deep" transform="translate(0, 44)" aria-hidden="true" />
                                <use href="#<?php echo esc_attr( $uid ); ?>-extrude-base" class="pks-mmap-extrude-layer is-mid" transform="translate(0, 26)" aria-hidden="true" />
                                <use href="#<?php echo esc_attr( $uid ); ?>-extrude-base" class="pks-mmap-extrude-layer is-rim" transform="translate(0, 10)" aria-hidden="true" />
                                <g class="pks-mmap-top-layer" filter="url(#<?php echo esc_attr( $uid ); ?>-shadow)">
                                    <?php foreach ( $districts_geo as $dg ) :
                                        $bn_d    = (string) $dg['bn'];
                                        $en_d    = (string) $dg['en'];
                                        $alias_d = $dist_aliases[ $bn_d ] ?? strtolower( $en_d );
                                        $c_val   = (int) ( $cnt_all[ $bn_d ] ?? 0 );
                                        $tier_d  = $c_val >= 15 ? '3' : ( $c_val >= 4 ? '2' : ( $c_val >= 1 ? '1' : '0' ) );
                                        $is_sel  = false;
                                        ?>
                                        <path
                                            class="pks-mmap-dist"
                                            d="<?php echo esc_attr( $dg['d'] ); ?>"
                                            data-mmap-dist="<?php echo esc_attr( $bn_d ); ?>"
                                            data-mmap-en="<?php echo esc_attr( $alias_d ); ?>"
                                            data-density="<?php echo esc_attr( $tier_d ); ?>"
                                            tabindex="0"
                                            role="button"
                                            aria-label="<?php echo esc_attr( $bn_d . ' জেলা: ' . pks_bn_digits( $c_val ) . ' জন সদস্য' ); ?>"
                                        />
                                    <?php endforeach; ?>
                                    <g class="pks-mmap-rivers" aria-hidden="true">
                                        <!-- অ্যাটলাস স্টাইল নদীপথ: যমুনা, পদ্মা, মেঘনা -->
                                        <defs>
                                            <path id="<?php echo esc_attr( $uid ); ?>-path-jamuna" d="M 885 410 C 855 495, 882 575, 854 660 C 826 745, 856 825, 838 910 C 820 995, 855 1075, 848 1165 C 842 1255, 875 1335, 862 1412" />
                                            <path id="<?php echo esc_attr( $uid ); ?>-path-padma" d="M 185 1048 C 265 1105, 345 1110, 425 1175 C 505 1240, 585 1235, 675 1295 C 755 1345, 810 1385, 862 1412 C 940 1455, 1025 1515, 1115 1548 C 1175 1570, 1215 1588, 1240 1605" />
                                            <path id="<?php echo esc_attr( $uid ); ?>-path-meghna" d="M 1495 975 C 1470 1045, 1415 1105, 1392 1175 C 1368 1245, 1355 1305, 1322 1375 C 1292 1440, 1295 1495, 1265 1555 C 1250 1585, 1245 1595, 1240 1605 C 1228 1695, 1252 1795, 1245 1895 C 1238 1995, 1268 2095, 1270 2205 C 1272 2245, 1275 2270, 1275 2290" />
                                        </defs>
                                        <!-- নরম জল-প্রান্ত (subtle shoreline halo) -->
                                        <use href="#<?php echo esc_attr( $uid ); ?>-path-jamuna" class="pks-mmap-river-bank" />
                                        <use href="#<?php echo esc_attr( $uid ); ?>-path-padma" class="pks-mmap-river-bank" />
                                        <use href="#<?php echo esc_attr( $uid ); ?>-path-meghna" class="pks-mmap-river-bank" />
                                        <!-- সূক্ষ্ম অ্যাটলাস জলরেখা -->
                                        <use href="#<?php echo esc_attr( $uid ); ?>-path-jamuna" class="pks-mmap-river-core" />
                                        <use href="#<?php echo esc_attr( $uid ); ?>-path-padma" class="pks-mmap-river-core" />
                                        <use href="#<?php echo esc_attr( $uid ); ?>-path-meghna" class="pks-mmap-river-core" />
                                        <!-- নদীপথ বরাবর বাঁকানো নাম (Curved Atlas Labels) -->
                                        <text class="pks-mmap-river-label" dy="-16"><textPath href="#<?php echo esc_attr( $uid ); ?>-path-jamuna" startOffset="48%" text-anchor="middle">যমুনা</textPath></text>
                                        <text class="pks-mmap-river-label" dy="-16"><textPath href="#<?php echo esc_attr( $uid ); ?>-path-padma" startOffset="44%" text-anchor="middle">পদ্মা</textPath></text>
                                        <text class="pks-mmap-river-label" dy="-16"><textPath href="#<?php echo esc_attr( $uid ); ?>-path-meghna" startOffset="40%" text-anchor="middle">মেঘনা</textPath></text>
                                    </g>
                                </g>
                            </g>
                        </svg>
                    </div>
                </div>

                <div class="pks-mmap-tooltip" data-mmap-tooltip hidden></div>

                <div class="pks-mmap-bottom-bar">
                    <div class="pks-mmap-legend" aria-label="সদস্য ঘনত্ব ও নদী নির্দেশিকা">
                        <span class="pks-mmap-leg-item"><i class="is-d0"></i> ০</span>
                        <span class="pks-mmap-leg-item"><i class="is-d1"></i> ১–৩</span>
                        <span class="pks-mmap-leg-item"><i class="is-d2"></i> ৪–১৪</span>
                        <span class="pks-mmap-leg-item"><i class="is-d3"></i> ১৫+</span>
                        <span class="pks-mmap-leg-item"><i class="is-river"></i> পদ্মা · মেঘনা · যমুনা</span>
                    </div>
                    <div class="pks-mmap-zoom-bar">
                        <button type="button" class="pks-mmap-zbtn" data-mmap-zoom="out" aria-label="জুম আউট">−</button>
                        <span class="pks-mmap-zlbl" data-mmap-zoom-lbl>১.০×</span>
                        <button type="button" class="pks-mmap-zbtn" data-mmap-zoom="reset" aria-label="ভিউ রিসেট">রিসেট</button>
                        <button type="button" class="pks-mmap-zbtn" data-mmap-zoom="in" aria-label="জুম ইন">+</button>
                    </div>
                </div>
                <div class="pks-mmap-hint-pill">ড্র্যাগ করে সরান · জুম ও জেলায় ক্লিক করে তালিকা দেখুন</div>
            </div>

            <aside class="pks-mmap-drawer" data-mmap-drawer aria-label="নির্বাচিত জেলার সদস্য তালিকা">
                <div class="pks-mmap-drawer-hdr">
                    <div class="pks-mmap-drawer-top">
                        <span class="pks-mmap-drawer-badge">নির্বাচিত জেলা</span>
                        <a class="pks-mmap-drawer-apply" data-mmap-apply-link href="<?php echo esc_url( '/membership/?district=' . rawurlencode( $def_dist ) ); ?>">+ সদস্য আবেদন</a>
                    </div>
                    <h3 class="pks-mmap-drawer-title" data-mmap-drawer-title><?php echo esc_html( $def_dist . ' জেলা' ); ?></h3>
                    <div class="pks-mmap-drawer-stat">
                        <?php echo $user_svg; ?>
                        <span data-mmap-drawer-count><?php echo esc_html( pks_bn_digits( (int) $init_res['total'] ) ); ?> জন নিবন্ধিত সদস্য</span>
                    </div>
                    <div class="pks-mmap-drawer-search-box">
                        <input type="search" class="pks-mmap-drawer-search" data-mmap-member-search placeholder="এই জেলার সদস্যের নাম বা নং খুঁজুন..." aria-label="এই জেলার সদস্য খুঁজুন">
                    </div>
                </div>

                <div class="pks-mmap-drawer-body">
                    <div class="pks-mmap-drawer-status" data-mmap-drawer-status><?php echo esc_html( $def_dist . ' জেলার অনুমোদিত সদস্য তালিকা' ); ?></div>
                    <div class="pks-mmap-drawer-list" data-mmap-drawer-list>
                        <?php foreach ( $init_res['members'] as $mem ) :
                            $m_init = mb_substr( $mem['name_bn'], 0, 1 );
                            ?>
                            <a class="pks-mmap-mcard" href="<?php echo esc_url( $mem['link'] ); ?>">
                                <span class="pks-mmap-mava">
                                    <?php if ( $mem['avatar_url'] ) : ?>
                                        <img src="<?php echo esc_url( $mem['avatar_url'] ); ?>" alt="<?php echo esc_attr( $mem['name_bn'] ); ?>" decoding="async">
                                    <?php else : ?>
                                        <span><?php echo esc_html( $m_init ); ?></span>
                                    <?php endif; ?>
                                </span>
                                <span class="pks-mmap-minfo">
                                    <strong><?php echo esc_html( $mem['name_bn'] ); ?></strong>
                                    <?php if ( $mem['name_en'] ) : ?>
                                        <small><?php echo esc_html( $mem['name_en'] ); ?></small>
                                    <?php endif; ?>
                                    <em><?php echo esc_html( $mem['employer'] ); ?><?php echo $mem['present_addr'] ? ' · ' . esc_html( $mem['present_addr'] ) : ''; ?></em>
                                    <span class="pks-mmap-mmeta">
                                        <span class="pks-mmap-mtier <?php echo $mem['is_life'] ? 'is-life' : ''; ?>"><?php echo esc_html( $mem['tier'] ); ?></span>
                                        <span class="pks-mmap-mno"><?php echo esc_html( $mem['mno'] ); ?></span>
                                    </span>
                                </span>
                                <span class="pks-mmap-marrow" aria-hidden="true">›</span>
                            </a>
                        <?php endforeach; ?>
                    </div>
                    <div class="pks-mmap-drawer-empty" data-mmap-drawer-empty<?php echo ! empty( $init_res['members'] ) ? ' hidden' : ''; ?>>
                        <strong data-mmap-empty-msg><?php echo esc_html( $def_dist . ' জেলায় কোনো সদস্য পাওয়া যায়নি (০ জন)' ); ?></strong>
                        <p>নতুন সদস্য অনুমোদিত হলে স্বয়ংক্রিয়ভাবে ম্যাপ ও তালিকায় যুক্ত হবে।</p>
                    </div>
                </div>
            </aside>
        </div>

        <script type="application/json" data-mmap-counts><?php echo wp_json_encode( $map_payload, JSON_UNESCAPED_UNICODE ); ?></script>
    </section>
    <?php
    return ob_get_clean();
} );

add_shortcode( 'pks_quick_reg', function () {
    ob_start();
    ?>
    <div class="pks-hero-form-card" aria-labelledby="pks-quick-reg-title">
      <div class="pks-hero-form-head">
        <h2 id="pks-quick-reg-title">সদস্য নিবন্ধন ফর্ম</h2>
      </div>
      <p class="pks-hero-form-sub">ফর্মের প্রথম ধাপ অনুযায়ী প্রাথমিক তথ্য দিয়ে পরবর্তী ধাপে পূর্ণাঙ্গ আবেদন সম্পন্ন করুন।</p>
      <form class="pks-quick-form" data-pks-quick-reg action="/membership/" method="get">
        <div>
          <label for="hq-name-bn">১. পেনশনভোগীর পূর্ণ নাম (বাংলা) *</label>
          <input id="hq-name-bn" name="name_bn" type="text" required placeholder="যেমন: মোঃ মাহবুবুর রহমান">
        </div>
        <div>
          <label for="hq-name-en">২. পেনশনভোগীর পূর্ণ নাম (ইংরেজি) *</label>
          <input id="hq-name-en" name="name_en" type="text" required placeholder="e.g. Md. Mahbubur Rahman">
        </div>
        <div class="pks-quick-row">
          <div>
            <label for="hq-mobile">৩. মোবাইল / হোয়াটসঅ্যাপ *</label>
            <input id="hq-mobile" name="mobile" type="tel" required placeholder="017XXXXXXXX">
          </div>
          <div>
            <label for="hq-email">৪. ই-মেইল ঠিকানা *</label>
            <input id="hq-email" name="email" type="email" required placeholder="name@example.com">
          </div>
        </div>
        <div>
          <label for="hq-addr">৫. বর্তমান ডাকযোগাযোগের ঠিকানা *</label>
          <input id="hq-addr" name="present_address" type="text" required placeholder="যেমন: মিরপুর-১০, ঢাকা">
        </div>
        <button type="submit" class="pks-quick-submit">পরবর্তী ধাপ ও পূর্ণ ফর্ম →</button>
      </form>
    </div>
    <?php
    return ob_get_clean();
} );

function pks_demo_settings() {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }
    $theme_active = 'pensioner-kallyan' === get_stylesheet();
    $installed    = get_option( 'pks_demo_installed' );
    $result       = null;
    if ( $theme_active && isset( $_POST['pks_seed'] ) ) {
        check_admin_referer( 'pks_seed_demo' );
        $result    = pks_install_demo( '2.1.0' === $installed || ! empty( $_POST['pks_force'] ) );
        $installed = ! is_wp_error( $result ) ? '2.1.0' : $installed;
    }
    ?>
    <div class="wrap">
        <h1>Pensioners Welfare Demo (ডেমো কন্টেন্ট ইনস্টলার)</h1>
        <p>Install or refresh the full demonstration site content, navigation menu, hero slider, subpage covers, 10 demands, news, notices, branches, and committee profiles.</p>
        <?php if ( is_wp_error( $result ) ) : ?>
            <div class="notice notice-error"><p><?php echo esc_html( $result->get_error_message() ); ?></p></div>
        <?php elseif ( '2.1.0' === $installed && isset( $_POST['pks_seed'] ) ) : ?>
            <div class="notice notice-success"><p>Demo v2.1 installed! Edit pages, posts, demands, and committee profiles from the WordPress dashboard, and customise layouts or menus under Appearance → Editor.</p></div>
        <?php endif; ?>

        <?php if ( ! $theme_active ) : ?>
            <p><strong>Step 1:</strong> Activate the <em>Pensioner Kallyan</em> theme under Appearance → Themes first.</p>
        <?php else : ?>
            <form method="post">
                <?php wp_nonce_field( 'pks_seed_demo' ); ?>
                <input type="hidden" name="pks_force" value="1">
                <?php submit_button( $installed ? 'Re-install / Refresh Demo Content' : 'Install Demo Content', 'primary', 'pks_seed' ); ?>
            </form>
        <?php endif; ?>
    </div>
    <?php
}

add_action( 'template_redirect', function () {
    if ( is_page( 'members' ) ) {
        $target = home_url( '/general-members/' );
        if ( ! empty( $_SERVER['QUERY_STRING'] ) ) {
            $target .= '?' . wp_unslash( $_SERVER['QUERY_STRING'] );
        }
        wp_safe_redirect( $target, 301 );
        exit;
    }
} );

add_action( 'admin_menu', function () {
    add_management_page( 'Pensioners Welfare Demo', 'Pensioners Welfare Demo', 'manage_options', 'pks-demo', 'pks_demo_settings' );
} );

add_shortcode( 'pks_profile_share', function ( $atts = array() ) {
    $atts = shortcode_atts( array(
        'label'    => 'প্রোফাইল শেয়ার করুন:',
        'label_en' => 'Share Profile:',
        'whatsapp' => 'yes',
        'facebook' => 'yes',
        'copy'     => 'yes',
        'native'   => 'yes',
    ), $atts, 'pks_profile_share' );

    $pid     = get_the_ID();
    $url     = $pid ? get_permalink( $pid ) : home_url( '/' );
    $title   = $pid ? wp_strip_all_tags( get_the_title( $pid ) ) : get_bloginfo( 'name' );
    $excerpt = $pid ? trim( wp_strip_all_tags( get_the_excerpt( $pid ) ) ) : '';
    $mno     = $pid ? trim( (string) get_post_meta( $pid, '_pks_member_no', true ) ) : '';

    $share_parts = array( $title );
    if ( $excerpt ) {
        $share_parts[] = $excerpt;
    }
    if ( $mno ) {
        $share_parts[] = 'সদস্য নং: ' . $mno;
    }
    $share_parts[] = 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ';
    $share_text    = implode( ' — ', $share_parts );

    $wa_href = 'https://wa.me/?text=' . rawurlencode( $share_text . ' ' . $url );
    $fb_href = 'https://www.facebook.com/sharer/sharer.php?u=' . rawurlencode( $url );

    $is_yes = function ( $v ) {
        return ! in_array( strtolower( trim( (string) $v ) ), array( 'no', '0', 'false', 'off' ), true );
    };

    $icon_wa = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>';
    $icon_fb = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>';
    $icon_cp = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>';
    $icon_sh = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>';

    $html  = '<div class="pks-profile-share" data-pks-share data-pks-share-url="' . esc_url( $url ) . '" data-pks-share-title="' . esc_attr( $title ) . '" data-pks-share-text="' . esc_attr( $share_text ) . '" role="group" aria-label="প্রোফাইল শেয়ার">';
    $html .= '<span class="pks-share-label" data-pks-share-label data-bn="' . esc_attr( $atts['label'] ) . '" data-en="' . esc_attr( $atts['label_en'] ) . '">' . esc_html( $atts['label'] ) . '</span>';
    $html .= '<div class="pks-share-actions">';
    if ( $is_yes( $atts['whatsapp'] ) ) {
        $html .= '<a class="pks-share-btn is-whatsapp" href="' . esc_url( $wa_href ) . '" target="_blank" rel="noopener noreferrer" data-pks-share-link data-bn="হোয়াটসঅ্যাপ" data-en="WhatsApp" aria-label="হোয়াটসঅ্যাপে প্রোফাইল শেয়ার করুন">' . $icon_wa . '<span class="pks-share-btn-txt">হোয়াটসঅ্যাপ</span></a>';
    }
    if ( $is_yes( $atts['facebook'] ) ) {
        $html .= '<a class="pks-share-btn is-facebook" href="' . esc_url( $fb_href ) . '" target="_blank" rel="noopener noreferrer" data-pks-share-link data-bn="ফেসবুক" data-en="Facebook" aria-label="ফেসবুকে প্রোফাইল শেয়ার করুন">' . $icon_fb . '<span class="pks-share-btn-txt">ফেসবুক</span></a>';
    }
    if ( $is_yes( $atts['copy'] ) ) {
        $html .= '<button type="button" class="pks-share-btn is-copy" data-pks-share-copy data-bn="লিংক কপি" data-en="Copy Link" aria-label="প্রোফাইল লিংক কপি করুন">' . $icon_cp . '<span class="pks-share-btn-txt">লিংক কপি</span></button>';
    }
    if ( $is_yes( $atts['native'] ) ) {
        $html .= '<button type="button" class="pks-share-btn is-native" data-pks-share-native data-bn="শেয়ার করুন" data-en="Share" aria-label="অন্যান্য মাধ্যমে শেয়ার করুন" hidden>' . $icon_sh . '<span class="pks-share-btn-txt">শেয়ার করুন</span></button>';
    }
    $html .= '</div>';
    $html .= '<span class="pks-share-feedback" data-pks-share-feedback role="status" aria-live="polite" hidden></span>';
    $html .= '</div>';

    return $html;
} );

add_filter( 'the_content', function ( $content ) {
    if ( ! is_singular( 'pks_profile' ) || ! in_the_loop() || ! is_main_query() ) {
        return $content;
    }
    $pid   = get_the_ID();
    $mno   = get_post_meta( $pid, '_pks_member_no', true );
    if ( ! $mno ) {
        $mno = sprintf( 'PWAB-%s-%03d', current_time( 'Y' ), (int) $pid );
    }
    // Avoid duplicating the Member ID when the profile body already renders it (e.g., stat strip / details list).
    $has_mno_in_content = ( '' !== $mno && false !== strpos( $content, $mno ) );
    $chip  = $has_mno_in_content
        ? ''
        : '<p class="pks-profile-serial-chip" data-pks-profile-serial-chip><span class="pks-serial-lbl">সদস্য নং</span><strong>' . esc_html( $mno ) . '</strong></p>';
    $roles = pks_get_profile_role_badges( $pid );
    $rhtml = '';
    if ( ! empty( $roles ) ) {
        $pills = '';
        foreach ( $roles as $role ) {
            $pills .= '<span class="pks-role-pill">' . esc_html( $role ) . '</span>';
        }
        $rhtml = '<div class="pks-profile-roles-wrap" data-pks-profile-roles><span class="pks-roles-lbl">পদবি ও দায়িত্ব:</span>' . $pills . '</div>';
    }
    return $chip . $rhtml . $content;
} );

add_action( 'add_meta_boxes', function () {
    add_meta_box(
        'pks_profile_serial_meta',
        'সদস্য নং, কমিটি অবস্থান ও পরিচিতি তথ্য (অটো-রাউটিং)',
        function ( $post ) {
            wp_nonce_field( 'pks_save_profile_meta', 'pks_profile_meta_nonce' );
            $catalog       = pks_member_group_catalog();
            $current_terms = wp_get_object_terms( $post->ID, 'pks_member_group', array( 'fields' => 'slugs' ) );
            if ( is_wp_error( $current_terms ) ) {
                $current_terms = array();
            }
            if ( 'auto-draft' === $post->post_status && empty( $current_terms ) ) {
                $current_terms = array( 'member' );
            }
            ?>
            <div style="background:#f6fbf8;border:1px solid #cce3d6;border-radius:8px;padding:12px 14px;margin-bottom:14px;">
                <p style="margin:0 0 8px;font-weight:600;color:#0e5e40;">কোন কোন মেনু ও পেজে দেখানো হবে? (প্রয়োজন অনুযায়ী একাধিক টিক দিন — সেভ করলেই স্বয়ংক্রিয়ভাবে নির্দিষ্ট মেনুতে যুক্ত হবে)</p>
                <input type="hidden" name="pks_group_checkboxes_submitted" value="1">
                <input type="hidden" id="pks_group_touched" name="pks_group_touched" value="0">
                <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:8px 14px;">
                    <?php foreach ( $catalog as $slug => $info ) :
                        $checked = in_array( $slug, $current_terms, true );
                        ?>
                        <label style="display:flex;align-items:flex-start;gap:6px;background:#fff;border:1px solid #d9e7df;border-radius:6px;padding:6px 8px;cursor:pointer;">
                            <input type="checkbox" name="pks_group_slugs[]" value="<?php echo esc_attr( $slug ); ?>" <?php checked( $checked ); ?> onchange="var t=document.getElementById('pks_group_touched');if(t)t.value='1';" style="margin-top:3px;">
                            <span>
                                <strong><?php echo esc_html( $info['label'] ); ?></strong><br>
                                <small style="color:#5c6f65;">পাবলিক লিংক: <code><?php echo esc_html( $info['route'] ); ?></code></small>
                            </span>
                        </label>
                    <?php endforeach; ?>
                </div>
            </div>
            <?php
            $fields = array(
                '_pks_member_no'           => sprintf( 'সদস্য নং (খালি রাখলে অটো নম্বর: PWAB-%s-XXX)', current_time( 'Y' ) ),
                '_pks_member_name_bn'      => 'বাংলা পূর্ণ নাম',
                '_pks_member_tier'         => 'পদবি / সদস্য ধরন (যেমন: সাধারণ সদস্য, আজীবন সদস্য, সভাপতি)',
                '_pks_extra_roles'         => 'অন্যান্য পদবি / অতিরিক্ত দায়িত্বসমূহ (| দিয়ে আলাদা করুন)',
                '_pks_member_employer'     => 'সাবেক দপ্তর / কর্মস্থল',
                '_pks_member_present_addr' => 'বর্তমান ঠিকানা / কর্মপরিধি',
                '_pks_member_district'     => 'জেলা (৬৪ জেলা · ম্যাপ ও জেলা কমিটির জন্য)',
                '_pks_member_upazila'      => 'উপজেলা (৪৯৫ উপজেলা · উপজেলা কমিটির জন্য)',
                '_pks_member_division'     => 'বিভাগ (৮ বিভাগ · বিভাগীয় কমিটির জন্য)',
            );
            echo '<datalist id="pks-admin-districts">';
            foreach ( pks_all_districts_flat() as $ad_dist ) {
                echo '<option value="' . esc_attr( $ad_dist ) . '">';
            }
            echo '</datalist>';

            echo '<datalist id="pks-admin-divisions">';
            foreach ( array_keys( pks_district_division_map() ) as $ad_div ) {
                echo '<option value="' . esc_attr( $ad_div ) . '">';
            }
            echo '</datalist>';

            echo '<datalist id="pks-admin-upazilas">';
            foreach ( pks_all_upazilas_list() as $ad_upz ) {
                $u_bn   = trim( (string) ( $ad_upz['bn'] ?? '' ) );
                $u_dist = trim( (string) ( $ad_upz['dist'] ?? '' ) );
                if ( '' !== $u_bn ) {
                    $opt_val = '' !== $u_dist ? ( $u_bn . ' (' . $u_dist . ')' ) : $u_bn;
                    echo '<option value="' . esc_attr( $opt_val ) . '">';
                }
            }
            echo '</datalist>';

            echo '<table class="form-table" role="presentation">';
            foreach ( $fields as $key => $label ) {
                $val  = get_post_meta( $post->ID, $key, true );
                $list = '';
                if ( '_pks_member_district' === $key ) {
                    $list = ' list="pks-admin-districts" placeholder="জেলা লিখুন বা তালিকা থেকে বেছে নিন"';
                } elseif ( '_pks_member_upazila' === $key ) {
                    $list = ' list="pks-admin-upazilas" placeholder="উপজেলা লিখুন (যেমন: সাভার)"';
                } elseif ( '_pks_member_division' === $key ) {
                    $list = ' list="pks-admin-divisions" placeholder="জেলা দিলে বিভাগ অটো যুক্ত হবে"';
                }
                echo '<tr><th><label for="' . esc_attr( $key ) . '">' . esc_html( $label ) . '</label></th>';
                echo '<td><input type="text" class="regular-text" id="' . esc_attr( $key ) . '" name="' . esc_attr( $key ) . '" value="' . esc_attr( $val ) . '"' . $list . '></td></tr>';
            }
            echo '</table>';
        },
        'pks_profile',
        'normal',
        'high'
    );
} );

add_action( 'save_post_pks_profile', function ( $post_id ) {
    if ( empty( $_POST['pks_profile_meta_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['pks_profile_meta_nonce'] ) ), 'pks_save_profile_meta' ) ) {
        return;
    }
    if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) {
        return;
    }
    if ( ! current_user_can( 'edit_post', $post_id ) ) {
        return;
    }
    $keys = array( '_pks_member_no', '_pks_member_name_bn', '_pks_member_tier', '_pks_extra_roles', '_pks_member_employer', '_pks_member_present_addr', '_pks_member_district', '_pks_member_upazila', '_pks_member_division' );
    foreach ( $keys as $key ) {
        if ( isset( $_POST[ $key ] ) ) {
            $val = sanitize_text_field( wp_unslash( $_POST[ $key ] ) );
            if ( '_pks_member_no' === $key && '' === $val ) {
                if ( function_exists( 'pks_generate_next_member_no' ) ) {
                    $val = pks_generate_next_member_no();
                } else {
                    global $wpdb;
                    $year     = current_time( 'Y' );
                    $prefix   = 'PWAB-' . $year . '-';
                    $existing = $wpdb->get_col(
                        $wpdb->prepare(
                            "SELECT meta_value FROM {$wpdb->postmeta} WHERE meta_key = %s AND meta_value LIKE %s",
                            '_pks_member_no',
                            $wpdb->esc_like( $prefix ) . '%'
                        )
                    );
                    $max = 0;
                    foreach ( (array) $existing as $ev ) {
                        if ( preg_match( '/^PWAB-\d{4}-(\d+)$/', (string) $ev, $m ) ) {
                            $max = max( $max, (int) $m[1] );
                        }
                    }
                    $val = $prefix . str_pad( (string) ( $max + 1 ), 3, '0', STR_PAD_LEFT );
                }
            }
            update_post_meta( $post_id, $key, $val );
        }
    }

    $saved_dist = trim( (string) get_post_meta( $post_id, '_pks_member_district', true ) );
    $saved_upz  = trim( (string) get_post_meta( $post_id, '_pks_member_upazila', true ) );
    $saved_addr = trim( (string) get_post_meta( $post_id, '_pks_member_present_addr', true ) );
    $saved_div  = trim( (string) get_post_meta( $post_id, '_pks_member_division', true ) );

    if ( '' !== $saved_upz ) {
        $resolved_u = pks_resolve_upazila_entry( $saved_upz, $saved_dist );
        if ( $resolved_u['bn'] !== $saved_upz ) {
            $saved_upz = $resolved_u['bn'];
            update_post_meta( $post_id, '_pks_member_upazila', $saved_upz );
        }
        if ( '' === $saved_dist && '' !== $resolved_u['dist'] ) {
            $saved_dist = $resolved_u['dist'];
            update_post_meta( $post_id, '_pks_member_district', $saved_dist );
        }
    }
    if ( '' === $saved_dist && '' !== $saved_addr && function_exists( 'pks_extract_district' ) ) {
        $saved_dist = pks_extract_district( '', $saved_addr );
        if ( $saved_dist ) {
            update_post_meta( $post_id, '_pks_member_district', $saved_dist );
        }
    }
    if ( '' === $saved_div && '' !== $saved_dist && function_exists( 'pks_district_to_division' ) ) {
        update_post_meta( $post_id, '_pks_member_division', pks_district_to_division( $saved_dist, $saved_addr ) );
    }

    $valid_slugs = array_keys( pks_member_group_catalog() );
    if ( isset( $_POST['pks_group_checkboxes_submitted'], $_POST['pks_group_touched'] ) && '1' === $_POST['pks_group_checkboxes_submitted'] && '1' === $_POST['pks_group_touched'] ) {
        $chosen = isset( $_POST['pks_group_slugs'] ) ? array_map( 'sanitize_text_field', wp_unslash( (array) $_POST['pks_group_slugs'] ) ) : array();
        $clean  = array_values( array_intersect( $chosen, $valid_slugs ) );
        if ( empty( $clean ) && 'publish' === get_post_status( $post_id ) ) {
            $clean = array( 'member' );
        }
        wp_set_object_terms( $post_id, $clean, 'pks_member_group', false );
    } elseif ( 'publish' === get_post_status( $post_id ) && ! has_term( $valid_slugs, 'pks_member_group', $post_id ) ) {
        wp_set_object_terms( $post_id, array( 'member' ), 'pks_member_group', false );
    }
} );

add_filter( 'manage_pks_profile_posts_columns', function ( $columns ) {
    $new = array();
    foreach ( $columns as $k => $v ) {
        $new[ $k ] = $v;
        if ( 'title' === $k ) {
            $new['pks_serial']   = 'সদস্য নং';
            $new['pks_location'] = 'জেলা / উপজেলা';
        }
    }
    return $new;
} );

add_action( 'manage_pks_profile_posts_custom_column', function ( $column, $post_id ) {
    if ( 'pks_serial' === $column ) {
        $mno = get_post_meta( $post_id, '_pks_member_no', true );
        echo '<strong>' . esc_html( $mno ?: '—' ) . '</strong>';
    } elseif ( 'pks_location' === $column ) {
        $d = get_post_meta( $post_id, '_pks_member_district', true );
        $u = get_post_meta( $post_id, '_pks_member_upazila', true );
        $v = get_post_meta( $post_id, '_pks_member_division', true );
        echo esc_html( $d ?: '—' );
        if ( $u ) {
            echo '<br><small>উপজেলা: ' . esc_html( $u ) . '</small>';
        } elseif ( $v ) {
            echo '<br><small>' . esc_html( $v ) . '</small>';
        }
    }
}, 10, 2 );
