<?php
/**
 * Plugin Name: Pensioners Welfare Demo Content
 * Description: Custom post types, interactive membership form, and full demo installer for Pensioners Welfare Association, Bangladesh.
 * Version: 2.1.0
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
        } elseif ( str_ends_with( $key, '-cutout' ) && is_readable( __DIR__ . '/media/' . $key . '.png' ) ) {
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
    foreach ( array(
        'committee'  => 'Executive Committee',
        'member'     => 'Approved Members',
        'founder'    => 'Founders',
        'advisory'   => 'Advisory Committee',
        'divisional'     => 'Divisional Committees',
        'district'       => 'District Committees',
        'citycorp'       => 'City Corporation Committees',
        'citycorp-north' => 'North City Corporation',
        'citycorp-south' => 'South City Corporation',
    ) as $slug => $name ) {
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

function pks_get_profile_role_badges( $pid ) {
    $map = array(
        'founder'        => 'প্রতিষ্ঠাতা সদস্য',
        'committee'      => 'কেন্দ্রীয় নির্বাহী কমিটি',
        'advisory'       => 'উপদেষ্টা পরিষদ',
        'divisional'     => 'বিভাগীয় সমন্বয়ক',
        'district'       => 'জেলা সমন্বয়ক',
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

    $allowed_groups = array( 'member', 'committee', 'founder', 'advisory', 'divisional', 'district', 'citycorp', 'citycorp-north', 'citycorp-south' );
    $group          = in_array( $atts['group'], $allowed_groups, true ) ? $atts['group'] : 'member';
    $design_map     = array(
        'member'         => 'general',
        'committee'      => 'executive',
        'founder'        => 'founder',
        'advisory'       => 'advisory',
        'divisional'     => 'regional',
        'district'       => 'regional',
        'citycorp'       => 'regional',
        'citycorp-north' => 'regional',
        'citycorp-south' => 'regional',
    );
    $allowed_designs = array( 'general', 'executive', 'founder', 'advisory', 'regional' );
    $design          = in_array( $atts['design'], $allowed_designs, true ) ? $atts['design'] : ( $design_map[ $group ] ?? 'general' );
    $is_committee    = ( 'committee' === $group );
    $is_general_dir  = ( 'member' === $group );
    $is_founder      = ( 'founder' === $group );
    $is_regional     = in_array( $group, array( 'divisional', 'district', 'citycorp', 'citycorp-north', 'citycorp-south' ), true );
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
        $fallback_pfx = $is_founder
            ? sprintf( 'FN-%02d', $idx + 1 )
            : ( 'advisory' === $group
                ? sprintf( 'AD-%02d', $idx + 1 )
                : ( $is_committee
                    ? sprintf( 'EC-%02d', $idx + 1 )
                    : ( 'citycorp-north' === $group
                        ? sprintf( 'CCN-%02d', $idx + 1 )
                        : ( 'citycorp-south' === $group ? sprintf( 'CCS-%02d', $idx + 1 ) : sprintf( 'PKS-2026-%03d', $idx + 1 ) ) ) ) );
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
        $roles       = pks_get_profile_role_badges( $pid );
        $search_blob = mb_strtolower( trim( $mno . ' ' . $name_bn . ' ' . $m->post_title . ' ' . $employer . ' ' . $present_addr . ' ' . $district . ' ' . $d_alias . ' ' . $division . ' ' . $service . ' ' . $tier . ' ' . implode( ' ', $roles ) ), 'UTF-8' );

        $rows_data[] = array(
            'id'           => $pid,
            'serial_bn'    => $serial_bn,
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
    $mno     = get_post_meta( $mid, '_pks_member_no', true ) ?: sprintf( 'PKS-2026-%03d', (int) $mid );
    $name_bn = get_post_meta( $mid, '_pks_member_name_bn', true );
    $title   = get_the_title( $mid );
    $emp     = get_post_meta( $mid, '_pks_member_employer', true ) ?: ( get_the_excerpt( $mid ) ?: 'পেনশনার কল্যাণ সমিতি' );
    $addr    = get_post_meta( $mid, '_pks_member_present_addr', true ) ?: '';
    $dist    = pks_extract_district( get_post_meta( $mid, '_pks_member_district', true ), $addr );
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
        'present_addr' => $addr ?: $dist,
        'district'     => $dist,
        'service'      => $srv,
        'link'         => get_permalink( $mid ),
        'avatar_url'   => $thumb ? $thumb : '',
    );
}

function pks_query_district_members( $district, $page = 1, $per_page = 12, $q = '', $tier = '' ) {
    $district = trim( (string) $district );
    $page     = max( 1, (int) $page );
    $per_page = max( 1, min( 24, (int) $per_page ) );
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
            array(
                'key'     => '_pks_member_present_addr',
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
                'terms'    => array( 'member', 'district' ),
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
                return rest_ensure_response( pks_query_district_members( $district, $page, $per_page, $q, $tier ) );
            },
        )
    );
} );

add_shortcode( 'pks_district_hub', function ( $atts = array() ) {
    $atts = shortcode_atts(
        array(
            'mode'         => 'branches',
            'default_tier' => 'all',
            'title'        => 'বিভাগ ও জেলা অনুযায়ী ৬৪ জেলা কমিটি',
            'kicker'       => 'সিনিয়র-বান্ধব ৬৪ জেলা ডিরেক্টরি · 3-STEP DIRECTORY',
        ),
        $atts,
        'pks_district_hub'
    );
    $hub_mode        = ( 'members' === strtolower( trim( (string) $atts['mode'] ) ) ) ? 'members' : 'branches';
    $is_members_mode = ( 'members' === $hub_mode );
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
            'mno'          => get_post_meta( $dp->ID, '_pks_member_no', true ) ?: sprintf( 'DST-%02d', count( $coordinators ) ),
            'name'         => get_post_meta( $dp->ID, '_pks_member_name_bn', true ) ?: $dp->post_title,
            'tier'         => preg_replace( '/\s*\([^)]*\)/u', '', (string) ( get_post_meta( $dp->ID, '_pks_member_tier', true ) ?: $d_name . ' জেলা' ) ),
            'employer'     => get_post_meta( $dp->ID, '_pks_member_employer', true ) ?: 'পেনশনার কল্যাণ সমিতি',
            'present_addr' => get_post_meta( $dp->ID, '_pks_member_present_addr', true ) ?: $d_name . ' জেলা শাখা',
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
                'terms'    => array( 'member', 'district' ),
            ),
        ),
    ) );
    foreach ( $mem_posts as $mp ) {
        $mid = $mp->ID;
        $md  = pks_extract_district(
            get_post_meta( $mid, '_pks_member_district', true ),
            get_post_meta( $mid, '_pks_member_present_addr', true )
        );
        $member_cnts[ $md ] = ( $member_cnts[ $md ] ?? 0 ) + 1;
    }

    $uid       = wp_unique_id( 'pks-dhub-' );
    $div_names = array_keys( $div_map );
    $first_div = $div_names[0] ?? 'ঢাকা';
    $first_dst = ( $div_map[ $first_div ][0] ?? 'ঢাকা' );
    $init_res  = pks_query_district_members( $first_dst, 1, 12, '', $def_tier );

    ob_start();
    ?>
    <section id="<?php echo esc_attr( $uid ); ?>" class="pks-dhub alignwide<?php echo $is_members_mode ? ' is-members-mode' : ''; ?>" data-pks-district-hub data-hub-mode="<?php echo esc_attr( $hub_mode ); ?>" data-default-division="<?php echo esc_attr( $first_div ); ?>" data-default-district="<?php echo esc_attr( $first_dst ); ?>" data-default-tier="<?php echo esc_attr( $def_tier ); ?>" data-rest-url="<?php echo esc_url( rest_url( 'pks/v1/district-members' ) ); ?>" aria-label="<?php echo esc_attr( $atts['title'] ); ?>">
        <div class="pks-dhub-head">
            <div class="pks-dhub-title-wrap">
                <span class="pks-roster-kicker"><?php echo esc_html( $atts['kicker'] ); ?></span>
                <h3><?php echo esc_html( $atts['title'] ); ?></h3>
                <p class="pks-dhub-sub">
                    <?php if ( $is_members_mode ) : ?>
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

        <div class="pks-dhub-step2">
            <div class="pks-dhub-step-hdr">
                <span class="pks-dhub-step-pill">ধাপ ২ · আপনার জেলায় ক্লিক করুন</span>
                <span class="pks-dhub-hint"><?php echo esc_html( $is_members_mode ? 'যেকোনো জেলায় ক্লিক করলে নিচেই সরাসরি ওই জেলার সাধারণ ও নিবন্ধিত সদস্যদের তালিকা দেখাবে' : 'যেকোনো জেলায় ক্লিক করলে নিচেই সরাসরি ওই জেলার সমন্বয়ক ও সদস্যদের তালিকা দেখাবে' ); ?></span>
            </div>
            <div class="pks-dhub-grid" data-hub-grid>
                <?php foreach ( $div_map as $div_name => $d_list ) :
                    foreach ( $d_list as $d_name ) :
                        $c_list    = $coordinators[ $d_name ] ?? array();
                        $c_cnt     = count( $c_list );
                        $m_cnt     = $member_cnts[ $d_name ] ?? 0;
                        $alias     = $dist_aliases[ $d_name ] ?? '';
                        $is_hidden = ( $div_name !== $first_div );
                        $is_sel    = ( $d_name === $first_dst );
                        $tile_cls  = 'pks-dhub-tile' . ( $is_sel ? ' is-selected' : '' ) . ( $c_cnt > 0 ? ' has-coord' : '' ) . ( $m_cnt > 0 ? ' has-members' : '' );
                        ?>
                        <button type="button" class="<?php echo esc_attr( $tile_cls ); ?>" data-hub-dist="<?php echo esc_attr( $d_name ); ?>" data-div="<?php echo esc_attr( $div_name ); ?>" data-en="<?php echo esc_attr( $alias ); ?>"<?php echo $is_hidden ? ' hidden' : ''; ?>>
                            <span class="pks-dhub-tile-top">
                                <strong class="pks-dhub-tile-name"><?php echo esc_html( $d_name ); ?> জেলা</strong>
                                <span class="pks-dhub-tile-div"><?php echo esc_html( $div_name ); ?></span>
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
            <p class="pks-dhub-empty" data-hub-empty hidden>এই নামে কোনো জেলা পাওয়া যায়নি। অন্য বানান বা ওপরের বিভাগ বাটনে চেষ্টা করুন।</p>
        </div>

        <div class="pks-dhub-step3" data-hub-spotlight>
            <div class="pks-dhub-spot-hdr">
                <div>
                    <span class="pks-dhub-step-pill is-red"><?php echo esc_html( $is_members_mode ? 'ধাপ ৩ · নির্বাচিত জেলার সদস্য ডিরেক্টরি' : 'ধাপ ৩ · নির্বাচিত জেলা ড্যাশবোর্ড' ); ?></span>
                    <h4 class="pks-dhub-spot-title" data-spot-title><?php echo esc_html( $is_members_mode ? $first_dst . ' জেলার সদস্য তালিকা' : $first_dst . ' জেলা কমিটি ও সদস্য তথ্য' ); ?></h4>
                    <p class="pks-dhub-spot-sub" data-spot-sub><?php echo esc_html( $is_members_mode ? $first_div . ' বিভাগ · নিবন্ধিত সদস্য: ' . pks_bn_digits( $init_res['total'] ) . ' জন' : $first_div . ' বিভাগ · দায়িত্বশীল সমন্বয়ক ও সাধারণ সদস্য পোর্টাল' ); ?></p>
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
        <p class="pks-quick-note">অথবা সরাসরি দেখুন: <a href="/member-benefits/">সদস্য ফি ও সুবিধা (১,৫০০/-)</a> · <a href="/general-members/">সদস্য নামের তালিকা</a></p>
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
        $mno = sprintf( 'PKS-%03d', (int) $pid );
    }
    $chip  = '<p class="pks-profile-serial-chip" data-pks-profile-serial-chip><span class="pks-serial-lbl">সদস্য নং</span><strong>' . esc_html( $mno ) . '</strong></p>';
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
        'সদস্য নং ও পরিচিতি তথ্য',
        function ( $post ) {
            wp_nonce_field( 'pks_save_profile_meta', 'pks_profile_meta_nonce' );
            $fields = array(
                '_pks_member_no'           => 'সদস্য নং (যেমন: PKS-2026-001, CCN-01)',
                '_pks_member_name_bn'      => 'বাংলা পূর্ণ নাম',
                '_pks_member_tier'         => 'পদবি / সদস্য ধরন',
                '_pks_extra_roles'         => 'অন্যান্য পদবি / অতিরিক্ত দায়িত্বসমূহ (| দিয়ে আলাদা করুন)',
                '_pks_member_employer'     => 'সাবেক দপ্তর / কর্মস্থল',
                '_pks_member_present_addr' => 'বর্তমান ঠিকানা / কর্মপরিধি',
                '_pks_member_district'     => 'জেলা',
                '_pks_member_division'     => 'বিভাগ',
            );
            echo '<table class="form-table" role="presentation">';
            foreach ( $fields as $key => $label ) {
                $val = get_post_meta( $post->ID, $key, true );
                echo '<tr><th><label for="' . esc_attr( $key ) . '">' . esc_html( $label ) . '</label></th>';
                echo '<td><input type="text" class="regular-text" id="' . esc_attr( $key ) . '" name="' . esc_attr( $key ) . '" value="' . esc_attr( $val ) . '"></td></tr>';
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
    $keys = array( '_pks_member_no', '_pks_member_name_bn', '_pks_member_tier', '_pks_extra_roles', '_pks_member_employer', '_pks_member_present_addr', '_pks_member_district', '_pks_member_division' );
    foreach ( $keys as $key ) {
        if ( isset( $_POST[ $key ] ) ) {
            $val = sanitize_text_field( wp_unslash( $_POST[ $key ] ) );
            if ( '_pks_member_no' === $key && '' === $val ) {
                global $wpdb;
                $existing = $wpdb->get_col( "SELECT meta_value FROM {$wpdb->postmeta} WHERE meta_key = '_pks_member_no'" );
                $used     = array_flip( $existing ?: array() );
                $seq      = max( 100, count( $used ) + 1 );
                do {
                    $candidate = sprintf( 'PKS-2026-%03d', $seq );
                    ++$seq;
                } while ( isset( $used[ $candidate ] ) );
                $val = $candidate;
            }
            update_post_meta( $post_id, $key, $val );
        }
    }
} );

add_filter( 'manage_pks_profile_posts_columns', function ( $columns ) {
    $new = array();
    foreach ( $columns as $k => $v ) {
        $new[ $k ] = $v;
        if ( 'title' === $k ) {
            $new['pks_serial'] = 'সদস্য নং';
        }
    }
    return $new;
} );

add_action( 'manage_pks_profile_posts_custom_column', function ( $column, $post_id ) {
    if ( 'pks_serial' === $column ) {
        $mno = get_post_meta( $post_id, '_pks_member_no', true );
        echo '<strong>' . esc_html( $mno ?: '—' ) . '</strong>';
    }
}, 10, 2 );
