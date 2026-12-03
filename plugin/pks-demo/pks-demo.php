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
        'logo'       => 'Pensioners Welfare Association Bangladesh circular emblem logo',
        'hero-1'     => 'Retired Bangladeshi couple smiling together on a sunlit veranda',
        'hero-2'     => 'Retired Bangladeshi civil servants conversing in a modern civic auditorium',
        'hero-3'     => 'Retired Bangladeshi couple reading pension documents over tea',
        'hero'       => 'Bangladeshi retired adults reading and discussing documents',
        'meeting'    => 'Bangladeshi pensioners gathered at an association meeting',
        'discussion' => 'Hands writing pension notes in a notebook',
        'notes'      => 'Policy notebook, pen, folders, and reading glasses on a wooden desk',
        'hall'       => 'Sunlit community meeting hall prepared for association seminar',
        'leaflet'    => 'Original Bengali leaflet detailing the ten demands of Pensioners Welfare Association, Bangladesh',
        'member-m1'  => 'Senior retired male pensioner portrait in cream panjabi',
        'member-m2'  => 'Senior retired male pensioner portrait in navy waistcoat',
        'member-m3'  => 'Senior retired male pensioner portrait at seminar',
        'member-m4'  => 'Senior retired male pensioner portrait with glasses',
        'member-f1'  => 'Senior retired female pensioner portrait in sage saree',
        'member-f2'  => 'Senior retired female pensioner portrait in cream saree',
        'member-f3'  => 'Senior retired female pensioner portrait smiling',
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
        $name = ( 'logo' === $key && is_readable( __DIR__ . '/media/logo.png' ) ) ? 'logo.png' : $key . '.jpg';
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
    if ( ! $force && '2.0.0' === get_option( 'pks_demo_installed' ) ) {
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
    foreach ( array( 'news' => 'News and activities', 'notices' => 'Notices' ) as $slug => $name ) {
        $term   = get_term_by( 'slug', $slug, 'category' );
        $result = $term ? array( 'term_id' => $term->term_id ) : wp_insert_term( $name, 'category', array( 'slug' => $slug ) );
        if ( is_wp_error( $result ) ) {
            return $result;
        }
        $categories[ $slug ] = (int) $result['term_id'];
    }

    $member_groups = array();
    foreach ( array( 'committee' => 'Executive Committee', 'member' => 'Approved Members' ) as $slug => $name ) {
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
            $post['post_category'] = array( $categories[ $entry['category'] ] );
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

    update_option( 'blogname', 'Pensioners Welfare Association, Bangladesh' );
    update_option( 'blogdescription', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ' );
    update_option( 'show_on_front', 'page' );
    if ( $home ) {
        update_option( 'page_on_front', $home );
    }
    global $wp_rewrite;
    $wp_rewrite->set_permalink_structure( '/updates/%postname%/' );
    $wp_rewrite->init();
    update_option( 'blog_public', 0 );
    if ( isset( $media['logo'] ) ) {
        set_theme_mod( 'custom_logo', $media['logo'] );
        update_option( 'site_icon', $media['logo'] );
    }
    update_option( 'pks_demo_installed', '2.0.0', false );
    flush_rewrite_rules( false );
    return true;
}

function pks_demo_settings() {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }
    $theme_active = 'pensioner-kallyan' === get_stylesheet();
    $installed    = get_option( 'pks_demo_installed' );
    $result       = null;
    if ( $theme_active && isset( $_POST['pks_seed'] ) ) {
        check_admin_referer( 'pks_seed_demo' );
        $result    = pks_install_demo( '2.0.0' === $installed || ! empty( $_POST['pks_force'] ) );
        $installed = ! is_wp_error( $result ) ? '2.0.0' : $installed;
    }
    ?>
    <div class="wrap">
        <h1>Pensioners Welfare Demo (ডেমো কন্টেন্ট ইনস্টলার)</h1>
        <p>Install or refresh the full demonstration site content, navigation menu, hero slider, subpage covers, 10 demands, news, notices, branches, and committee profiles.</p>
        <?php if ( is_wp_error( $result ) ) : ?>
            <div class="notice notice-error"><p><?php echo esc_html( $result->get_error_message() ); ?></p></div>
        <?php elseif ( '2.0.0' === $installed && isset( $_POST['pks_seed'] ) ) : ?>
            <div class="notice notice-success"><p>Demo v2.0 installed! Edit pages, posts, demands, and committee profiles from the WordPress dashboard, and customise layouts or menus under Appearance → Editor.</p></div>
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
