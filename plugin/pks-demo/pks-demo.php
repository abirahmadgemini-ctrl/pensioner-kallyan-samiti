<?php
/**
 * Plugin Name: Pensioners Welfare Demo Content
 * Description: Custom post types, interactive membership form, and full demo installer for Pensioners Welfare Association, Bangladesh.
 * Version: 2.0.0
 * Requires at least: 6.6
 * Requires PHP: 8.1
 */

defined( 'ABSPATH' ) || exit;
require_once __DIR__ . '/membership.php';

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
    foreach ( array( 'committee' => 'Executive Committee', 'member' => 'Approved Members', 'founder' => 'Founders', 'advisory' => 'Advisory Committee' ) as $slug => $name ) {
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

        if ( ! empty( $entry['member_group'] ) && isset( $member_groups[ $entry['member_group'] ] ) ) {
            wp_set_object_terms( $id, array( $member_groups[ $entry['member_group'] ] ), 'pks_member_group', false );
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

add_shortcode( 'pks_member_table', function ( $atts = array() ) {
    $atts = shortcode_atts(
        array(
            'group'        => 'member',
            'default_tier' => 'all',
            'default_view' => 'cards',
            'per_page'     => '12',
            'title'        => 'অনুমোদিত সদস্যদের তালিকা',
            'kicker'       => 'নিবন্ধিত ও যাচাইকৃত সদস্যবৃন্দ · VERIFIED DIRECTORY',
        ),
        $atts,
        'pks_member_table'
    );

    $group          = in_array( $atts['group'], array( 'member', 'committee', 'founder', 'advisory' ), true ) ? $atts['group'] : 'member';
    $is_committee   = ( 'committee' !== $group ) ? false : true;
    $is_general_dir = ( 'member' === $group );
    $is_founder     = ( 'founder' === $group );
    $default_tier   = in_array( $atts['default_tier'], array( 'all', 'general', 'life' ), true ) ? $atts['default_tier'] : 'all';
    $default_view   = in_array( $atts['default_view'], array( 'hierarchy', 'cards', 'slider', 'compact', 'list' ), true ) ? $atts['default_view'] : 'cards';
    $per_page       = max( 4, (int) $atts['per_page'] );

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
        $fallback_pfx = $is_founder ? sprintf( 'প্রতিষ্ঠাতা %s', pks_bn_digits( sprintf( '%02d', $idx + 1 ) ) ) : ( 'advisory' === $group ? sprintf( 'AD-%02d', $idx + 1 ) : ( $is_committee ? sprintf( 'EC-%02d', $idx + 1 ) : sprintf( 'PKS-2026-%03d', $idx + 1 ) ) );
        $mno          = get_post_meta( $pid, '_pks_member_no', true ) ?: $fallback_pfx;
        $name_bn      = get_post_meta( $pid, '_pks_member_name_bn', true );
        $employer     = get_post_meta( $pid, '_pks_member_employer', true ) ?: ( $m->post_excerpt ?: 'পেনশনার কল্যাণ সমিতি' );
        $service      = get_post_meta( $pid, '_pks_member_service_type', true ) ?: 'Civilian';
        $present_addr = get_post_meta( $pid, '_pks_member_present_addr', true ) ?: ( get_post_meta( $pid, '_pks_member_district', true ) ?: 'কেন্দ্রীয় দপ্তর, ঢাকা' );
        $district     = pks_extract_district( get_post_meta( $pid, '_pks_member_district', true ), $present_addr );
        $division     = get_post_meta( $pid, '_pks_member_division', true ) ?: pks_district_to_division( $district, $present_addr );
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
        $search_blob = mb_strtolower( trim( $mno . ' ' . $name_bn . ' ' . $m->post_title . ' ' . $employer . ' ' . $present_addr . ' ' . $district . ' ' . $d_alias . ' ' . $division . ' ' . $service . ' ' . $tier ), 'UTF-8' );

        $rows_data[] = array(
            'id'           => $pid,
            'mno'          => $mno,
            'name_bn'      => $name_bn,
            'name_en'      => $m->post_title,
            'employer'     => $employer,
            'service'      => $service,
            'present_addr' => $present_addr,
            'district'     => $district,
            'dist_aliases' => $d_alias,
            'division'     => $division,
            'tier'         => $tier,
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
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন প্রতিষ্ঠাতা সদস্য স্তরভিত্তিক তালিকাভুক্ত';
    } elseif ( 'advisory' === $group ) {
        $count_headline = 'মোট ' . esc_html( $tot_bn ) . ' জন উপদেষ্টা পরিষদের সদস্য তালিকাভুক্ত';
    }
    ob_start();
    ?>
    <div id="<?php echo esc_attr( $uid ); ?>" class="pks-roster pks-member-table alignwide is-view-<?php echo esc_attr( $default_view ); ?> <?php echo ! $is_general_dir ? 'is-committee-roster' : ''; ?>" data-pks-roster data-group="<?php echo esc_attr( $group ); ?>" data-default-tier="<?php echo esc_attr( $default_tier ); ?>" data-default-view="<?php echo esc_attr( $default_view ); ?>" data-default-perpage="<?php echo esc_attr( (string) $per_page ); ?>" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
        <div class="pks-roster-head">
            <div class="pks-roster-title-wrap">
                <span class="pks-roster-kicker"><?php echo esc_html( $atts['kicker'] ); ?></span>
                <h3><?php echo esc_html( $atts['title'] ); ?></h3>
                <p class="pks-roster-count" data-pks-roster-count><?php echo $count_headline; ?></p>
            </div>
            <div class="pks-roster-controls">
                <label class="screen-reader-text" for="<?php echo esc_attr( $uid ); ?>-q">সদস্য খুঁজুন</label>
                <input id="<?php echo esc_attr( $uid ); ?>-q" type="search" class="pks-roster-search" data-pks-roster-search placeholder="<?php echo ! $is_general_dir ? 'নাম বা পদবি খুঁজুন...' : 'নাম, জেলা, দপ্তর বা আইডি খুঁজুন...'; ?>">
                <?php if ( $is_general_dir ) : ?>
                <div class="pks-roster-filters" role="group" aria-label="সদস্য ধরন ফিল্টার">
                    <button type="button" class="pks-roster-filter <?php echo 'all' === $default_tier ? 'is-active' : ''; ?>" data-pks-roster-filter="all" aria-pressed="<?php echo 'all' === $default_tier ? 'true' : 'false'; ?>">সকল (<?php echo esc_html( $tot_bn ); ?>)</button>
                    <button type="button" class="pks-roster-filter is-green <?php echo 'general' === $default_tier ? 'is-active' : ''; ?>" data-pks-roster-filter="general" aria-pressed="<?php echo 'general' === $default_tier ? 'true' : 'false'; ?>">সাধারণ সদস্য (<?php echo esc_html( $gen_bn ); ?>)</button>
                    <button type="button" class="pks-roster-filter is-red <?php echo 'life' === $default_tier ? 'is-active' : ''; ?>" data-pks-roster-filter="life" aria-pressed="<?php echo 'life' === $default_tier ? 'true' : 'false'; ?>">আজীবন (<?php echo esc_html( $life_bn ); ?>)</button>
                </div>
                <?php endif; ?>
                <div class="pks-roster-views" role="group" aria-label="তালিকা দেখার ধরন">
                    <?php if ( $is_founder ) : ?>
                        <button type="button" class="pks-roster-view-btn <?php echo 'hierarchy' === $default_view ? 'is-active' : ''; ?>" data-pks-roster-view="hierarchy" aria-pressed="<?php echo 'hierarchy' === $default_view ? 'true' : 'false'; ?>">স্তরভিত্তিক কার্ড</button>
                    <?php endif; ?>
                    <button type="button" class="pks-roster-view-btn <?php echo 'cards' === $default_view ? 'is-active' : ''; ?>" data-pks-roster-view="cards" aria-pressed="<?php echo 'cards' === $default_view ? 'true' : 'false'; ?>">কার্ড ভিউ</button>
                    <button type="button" class="pks-roster-view-btn <?php echo 'slider' === $default_view ? 'is-active' : ''; ?>" data-pks-roster-view="slider" aria-pressed="<?php echo 'slider' === $default_view ? 'true' : 'false'; ?>">স্লাইডার / সোয়াইপ</button>
                    <button type="button" class="pks-roster-view-btn <?php echo 'compact' === $default_view ? 'is-active' : ''; ?>" data-pks-roster-view="compact" aria-pressed="<?php echo 'compact' === $default_view ? 'true' : 'false'; ?>">কমপ্যাক্ট গ্রিড</button>
                    <button type="button" class="pks-roster-view-btn <?php echo 'list' === $default_view ? 'is-active' : ''; ?>" data-pks-roster-view="list" aria-pressed="<?php echo 'list' === $default_view ? 'true' : 'false'; ?>">তালিকা</button>
                </div>
            </div>
        </div>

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
            $render_roster_card = function ( $r ) {
                ?>
                <article class="pks-roster-row <?php echo $r['is_life'] ? 'is-life' : 'is-general'; ?>" data-tier="<?php echo $r['is_life'] ? 'life' : 'general'; ?>" data-division="<?php echo esc_attr( $r['division'] ); ?>" data-district="<?php echo esc_attr( $r['district'] ); ?>" data-dist-en="<?php echo esc_attr( $r['dist_aliases'] ); ?>" data-service="<?php echo esc_attr( $r['service'] ); ?>" data-search="<?php echo esc_attr( $r['search_blob'] ); ?>">
                    <div class="pks-roster-card-banner" aria-hidden="true">
                        <span class="pks-member-id-pill"><?php echo esc_html( $r['mno'] ); ?></span>
                        <span class="pks-tier-pill <?php echo $r['is_life'] ? 'is-life' : 'is-general'; ?>"><?php echo esc_html( $r['tier'] ); ?></span>
                    </div>
                    <div class="pks-roster-identity">
                        <a class="pks-roster-avatar" href="<?php echo esc_url( $r['link'] ); ?>" aria-hidden="true" tabindex="-1">
                            <?php echo $r['avatar'] ? $r['avatar'] : '<span class="pks-roster-initials">' . esc_html( mb_substr( $r['name_bn'] ?: $r['name_en'], 0, 1 ) ) . '</span>'; ?>
                        </a>
                        <div class="pks-roster-main">
                            <div class="pks-roster-topmeta">
                                <span class="pks-member-id-pill"><?php echo esc_html( $r['mno'] ); ?></span>
                                <span class="pks-tier-pill <?php echo $r['is_life'] ? 'is-life' : 'is-general'; ?>"><?php echo esc_html( $r['tier'] ); ?></span>
                            </div>
                            <h4 class="pks-roster-name">
                                <a class="pks-member-row-link" href="<?php echo esc_url( $r['link'] ); ?>"><?php echo esc_html( $r['name_bn'] ?: $r['name_en'] ); ?></a>
                            </h4>
                            <?php if ( $r['name_bn'] && $r['name_en'] !== $r['name_bn'] ) : ?>
                                <div class="pks-roster-en"><?php echo esc_html( $r['name_en'] ); ?></div>
                            <?php endif; ?>
                        </div>
                    </div>
                    <div class="pks-roster-org">
                        <strong class="pks-roster-desig"><?php echo esc_html( $r['employer'] ); ?></strong>
                        <span class="pks-roster-dept"><?php echo esc_html( $r['present_addr'] ); ?></span>
                    </div>
                    <div class="pks-roster-card-foot">
                        <div class="pks-roster-tags">
                            <span class="pks-meta-chip is-district">📍 <?php echo esc_html( $r['district'] ); ?></span>
                            <span class="pks-meta-chip is-service"><?php echo esc_html( $r['service'] ); ?></span>
                        </div>
                        <div class="pks-roster-action">
                            <a class="pks-table-profile-btn" href="<?php echo esc_url( $r['link'] ); ?>">প্রোফাইল দেখুন →</a>
                        </div>
                    </div>
                </article>
                <?php
            };

            if ( $is_founder ) :
                $founder_tiers = array(
                    '1' => array( 'is-tier-apex', 'স্তর ০১ · সর্বোচ্চ প্রতিষ্ঠাতা নেতৃত্ব', 'প্রতিষ্ঠাতা ও কেন্দ্রীয় সভাপতি', '১ জন শীর্ষ পদাধিকারী', 'is-cols-1' ),
                    '2' => array( 'is-tier-exec', 'স্তর ০২ · নির্বাহী ও সহ-প্রতিষ্ঠাতা নেতৃত্ব', 'প্রতিষ্ঠাতা সাধারণ সম্পাদক ও সহ-প্রতিষ্ঠাতা', '২ জন দায়িত্বশীল', 'is-cols-2' ),
                    '3' => array( 'is-tier-advisors', 'স্তর ০৩ · প্রতিষ্ঠাতা উপদেষ্টা ও সমন্বয়ক পর্ষদ', 'উপদেষ্টা, অর্থ ও সাংগঠনিক সমন্বয়কবৃন্দ', '৩ জন সমন্বয়ক ও উপদেষ্টা', 'is-cols-3' ),
                    '4' => array( 'is-tier-members', 'স্তর ০৪ · অন্যান্য প্রতিষ্ঠাতা সদস্যবৃন্দ', 'অন্যান্য সম্মানিত প্রতিষ্ঠাতা সদস্য (আলাদা আলাদা কার্ড)', 'একাধিক প্রতিষ্ঠাতা সদস্য', 'is-cols-multi' ),
                );
                foreach ( $founder_tiers as $tk => list( $tcls, $teye, $ttitle, $tcnt, $tcols ) ) :
                    $tk_str    = (string) $tk;
                    $tier_rows = array_values( array_filter( $rows_data, function ( $item ) use ( $tk_str ) { return $item['ftier'] === $tk_str; } ) );
                    if ( empty( $tier_rows ) ) continue;
                    ?>
                    <section class="pks-tier-band <?php echo esc_attr( $tcls ); ?>" data-founder-tier-band="<?php echo esc_attr( $tk ); ?>">
                        <div class="pks-tier-head">
                            <div>
                                <span class="pks-tier-eyebrow"><?php echo esc_html( $teye ); ?></span>
                                <h3 class="pks-tier-title"><?php echo esc_html( $ttitle ); ?></h3>
                            </div>
                            <span class="pks-tier-count"><?php echo esc_html( $tcnt ); ?></span>
                        </div>
                        <div class="pks-tier-cards <?php echo esc_attr( $tcols ); ?>">
                            <?php foreach ( $tier_rows as $r ) { $render_roster_card( $r ); } ?>
                        </div>
                    </section>
                    <?php
                endforeach;
            else :
                foreach ( $rows_data as $r ) {
                    $render_roster_card( $r );
                }
            endif;
            ?>
        </div>
        <div class="pks-roster-slider-bar" data-pks-roster-slider-bar hidden>
            <button type="button" class="pks-page-btn pks-slider-prev" data-pks-roster-sprev>← পূর্ববর্তী</button>
            <span class="pks-page-summary pks-slider-pos" data-pks-roster-spos>১ / ১</span>
            <button type="button" class="pks-page-btn pks-slider-next" data-pks-roster-snext>পরবর্তী →</button>
        </div>
        <div class="pks-roster-pagination" data-pks-roster-pager hidden></div>
        <p class="pks-roster-empty" data-pks-roster-empty hidden>কোনো সদস্য খুঁজে পাওয়া যায়নি। অন্য নাম, জেলা বা ফিল্টার চেষ্টা করুন।</p>
    </div>
    <?php
    return ob_get_clean();
} );

add_shortcode( 'pks_quick_reg', function () {
    ob_start();
    ?>
    <div class="pks-hero-form-card" aria-labelledby="pks-quick-reg-title">
      <div class="pks-hero-form-head">
        <h2 id="pks-quick-reg-title">সদস্য নিবন্ধন ফর্ম</h2>
        <span class="pks-hero-form-badge">সিনিয়র-বান্ধব</span>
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
            <label for="hq-mobile">৬. মোবাইল / হোয়াটসঅ্যাপ *</label>
            <input id="hq-mobile" name="mobile" type="tel" required placeholder="017XXXXXXXX">
          </div>
          <div>
            <label for="hq-email">৭. ই-মেইল ঠিকানা *</label>
            <input id="hq-email" name="email" type="email" required placeholder="name@example.com">
          </div>
        </div>
        <div>
          <label for="hq-addr">৮. বর্তমান ডাকযোগাযোগের ঠিকানা *</label>
          <input id="hq-addr" name="present_address" type="text" required placeholder="যেমন: মিরপুর-১০, ঢাকা">
        </div>
        <button type="submit" class="pks-quick-submit">পরবর্তী ধাপ ও পূর্ণ ফর্ম →</button>
        <p class="pks-quick-note">অথবা সরাসরি দেখুন: <a href="/member-benefits/">সদস্য ফি ও সুবিধা (১,৫০০/-)</a> · <a href="/members/">সদস্য নামের তালিকা</a></p>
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

add_action( 'admin_menu', function () {
    add_management_page( 'Pensioners Welfare Demo', 'Pensioners Welfare Demo', 'manage_options', 'pks-demo', 'pks_demo_settings' );
} );
