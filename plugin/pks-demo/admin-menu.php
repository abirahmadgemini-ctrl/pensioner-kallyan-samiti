<?php
defined( 'ABSPATH' ) || exit;

/**
 * Structured Bengali WP-Admin Navigation matching the 6 public site menus + Membership Form.
 * Clicking any top-level menu shows a clean visual dashboard of its sub-pages with
 * direct Edit (Block Editor) and View buttons, so admins can edit every section effortlessly.
 */

function pks_admin_menu_sections() {
    return array(
        'pks-menu-about' => array(
            'title' => 'পরিচিতি',
            'desc'  => 'সংগঠনের পরিচিতি, লক্ষ্য, উদ্দেশ্য, পূর্ণাঙ্গ গঠনতন্ত্র ও নিবন্ধন নথিপত্র সম্পাদনা করুন।',
            'icon'  => 'dashicons-building',
            'pos'   => 26,
            'items' => array(
                array( 'label' => 'প্রতিষ্ঠান সম্পর্কে', 'slug' => 'about', 'type' => 'page' ),
                array( 'label' => 'লক্ষ্য ও উদ্দেশ্য', 'slug' => 'aims', 'type' => 'page' ),
                array( 'label' => 'উদ্দেশ্য (Objectives)', 'slug' => 'objectives', 'type' => 'page' ),
                array( 'label' => 'ভবিষ্যৎ কর্মপরিকল্পনা', 'slug' => 'future-plan', 'type' => 'page' ),
                array( 'label' => 'সমিতির গঠনতন্ত্র (২৫ ধারা)', 'slug' => 'constitution', 'type' => 'page' ),
                array( 'label' => 'রেজিস্ট্রেশন ডকুমেন্টস', 'slug' => 'registration-documents', 'type' => 'page' ),
                array( 'label' => 'সমঝোতা স্মারক (MOU)', 'slug' => 'mou', 'type' => 'page' ),
                array( 'label' => 'মূল বাংলা লিফলেট', 'slug' => 'leaflet', 'type' => 'page' ),
            ),
        ),
        'pks-menu-leadership' => array(
            'title' => 'নেতৃত্ব',
            'desc'  => 'নির্বাহী কমিটি, প্রতিষ্ঠাতা, উপদেষ্টা পরিষদ, বিভাগীয়/জেলা/সিটি কমিটি ও সাধারণ সদস্য পরিচালনা করুন।',
            'icon'  => 'dashicons-groups',
            'pos'   => 27,
            'items' => array(
                array( 'label' => 'নির্বাহী কমিটি (১৩ জন)', 'group' => 'committee', 'route' => '/committee/', 'type' => 'group' ),
                array( 'label' => 'ফাউন্ডারস (৪ জন)', 'group' => 'founder', 'route' => '/founders/', 'type' => 'group' ),
                array( 'label' => 'উপদেষ্টা কমিটি', 'group' => 'advisory', 'route' => '/advisory-committee/', 'type' => 'group' ),
                array( 'label' => 'বিভাগীয় কমিটি', 'group' => 'divisional', 'route' => '/divisional-committees/', 'type' => 'group' ),
                array( 'label' => 'জেলা কমিটি (৬৪ জেলা)', 'group' => 'district', 'route' => '/branches/', 'type' => 'group' ),
                array( 'label' => 'উত্তর সিটি কর্পোরেশন', 'group' => 'citycorp-north', 'route' => '/north-city-corporation/', 'type' => 'group' ),
                array( 'label' => 'দক্ষিণ সিটি কর্পোরেশন', 'group' => 'citycorp-south', 'route' => '/south-city-corporation/', 'type' => 'group' ),
                array( 'label' => 'সাধারণ সদস্য (৩৯ জন)', 'group' => 'member', 'route' => '/general-members/', 'type' => 'group' ),
                array( 'label' => 'হোমপেজ সম্পাদনা', 'slug' => 'home', 'type' => 'page' ),
            ),
        ),
        'pks-menu-activities' => array(
            'title' => 'সেবামূলক কার্যক্রম',
            'desc'  => 'সেবামূলক কাজ, ১০ দফা দাবি, জাতীয় পেনশন দিবস এবং বার্ষিক পরিকল্পনা/প্রতিবেদন/বাজেট সম্পাদনা করুন।',
            'icon'  => 'dashicons-heart',
            'pos'   => 28,
            'items' => array(
                array( 'label' => 'সেবামূলক কাজ', 'slug' => 'social-work', 'type' => 'page' ),
                array( 'label' => 'আমাদের ১০ দফা ন্যায্য দাবি', 'slug' => 'our-advocacy', 'type' => 'page' ),
                array( 'label' => 'জাতীয় পেনশন দিবস (২৭ জুন)', 'slug' => 'national-pension-day', 'type' => 'page' ),
                array( 'label' => 'স্বতন্ত্র মন্ত্রণালয় প্রস্তাব', 'slug' => 'ministry-proposal', 'type' => 'page' ),
                array( 'label' => 'বার্ষিক পরিকল্পনা', 'slug' => 'annual-plan', 'type' => 'page' ),
                array( 'label' => 'বার্ষিক বাজেট', 'slug' => 'annual-budget', 'type' => 'page' ),
                array( 'label' => 'বার্ষিক কার্যক্রম প্রতিবেদন', 'slug' => 'annual-activity-report', 'type' => 'page' ),
                array( 'label' => 'সাধারণ সভা রেজোলিউশন', 'slug' => 'general-meeting-resolutions', 'type' => 'page' ),
                array( 'label' => 'বার্ষিক আয়-ব্যয়ের হিসাব', 'slug' => 'annual-accounts', 'type' => 'page' ),
            ),
        ),
        'pks-menu-info' => array(
            'title' => 'তথ্যকেন্দ্র',
            'desc'  => 'নোটিশ, সংবাদ, টিভি নিউজ, নিউজপেপার, অনলাইন পোর্টাল, প্রকাশনা ও FAQ সম্পাদনা করুন।',
            'icon'  => 'dashicons-media-document',
            'pos'   => 29,
            'items' => array(
                array( 'label' => 'সকল নোটিশ', 'slug' => 'notices', 'type' => 'page' ),
                array( 'label' => 'সংবাদ ও মিডিয়া', 'slug' => 'news', 'type' => 'page' ),
                array( 'label' => 'টিভি নিউজ', 'slug' => 'tv-news', 'type' => 'page' ),
                array( 'label' => 'নিউজপেপার', 'slug' => 'newspaper', 'type' => 'page' ),
                array( 'label' => 'অনলাইন পোর্টাল', 'slug' => 'online-portal', 'type' => 'page' ),
                array( 'label' => 'প্রকাশনা (Publications)', 'slug' => 'publications', 'type' => 'page' ),
                array( 'label' => 'জিজ্ঞাসিত প্রশ্ন (FAQ)', 'slug' => 'faq', 'type' => 'page' ),
                array( 'label' => 'সকল পোস্ট / সংবাদ যুক্ত করুন', 'url' => 'edit.php', 'type' => 'admin' ),
            ),
        ),
        'pks-menu-gallery' => array(
            'title' => 'গ্যালারি',
            'desc'  => 'ফটো গ্যালারি, ভিডিও গ্যালারি ও মিডিয়া লাইব্রেরির ছবি-ভিডিও পরিচালনা করুন।',
            'icon'  => 'dashicons-format-gallery',
            'pos'   => 30,
            'items' => array(
                array( 'label' => 'ফটো গ্যালারি', 'slug' => 'photo-gallery', 'type' => 'page' ),
                array( 'label' => 'ভিডিও গ্যালারি', 'slug' => 'video-gallery', 'type' => 'page' ),
                array( 'label' => 'মিডিয়া লাইব্রেরি (ছবি/PDF)', 'url' => 'upload.php', 'type' => 'admin' ),
            ),
        ),
        'pks-menu-contact' => array(
            'title' => 'যোগাযোগ',
            'desc'  => 'যোগাযোগ পাতা, হোয়াটসঅ্যাপ কমিউনিটি, গোপনীয়তা নীতি ও শর্তাবলি সম্পাদনা করুন।',
            'icon'  => 'dashicons-phone',
            'pos'   => 31,
            'items' => array(
                array( 'label' => 'যোগাযোগ পাতা', 'slug' => 'contact', 'type' => 'page' ),
                array( 'label' => 'হোয়াটসঅ্যাপ কমিউনিটি', 'slug' => 'whatsapp-community', 'type' => 'page' ),
                array( 'label' => 'গোপনীয়তা নীতি', 'slug' => 'privacy', 'type' => 'page' ),
                array( 'label' => 'শর্তাবলি', 'slug' => 'terms', 'type' => 'page' ),
            ),
        ),
        'pks-menu-membership' => array(
            'title' => 'সদস্য নিবন্ধন ফর্ম',
            'desc'  => 'নতুন সদস্য আবেদন যাচাই ও অনুমোদন (PWAB-YYYY-NNN অটো-আইডি), ম্যানুয়াল সদস্য যোগ এবং ফর্ম নির্দেশনা পরিচালনা করুন।',
            'icon'  => 'dashicons-clipboard',
            'pos'   => 32,
            'items' => array(
                array( 'label' => 'আবেদন যাচাই ও অনুমোদন (Pending)', 'url' => 'edit.php?post_type=pks_profile&page=pks-membership-requests', 'type' => 'admin' ),
                array( 'label' => 'নতুন সদস্য যোগ করুন (অটো-আইডি)', 'url' => 'post-new.php?post_type=pks_profile', 'type' => 'admin' ),
                array( 'label' => 'সদস্য নিবন্ধন ফর্ম পাতা', 'slug' => 'membership', 'type' => 'page' ),
                array( 'label' => 'ফর্ম নির্দেশনা পাতা', 'slug' => 'membership-instructions', 'type' => 'page' ),
                array( 'label' => 'মেম্বার বেনিফিট ও ফি', 'slug' => 'member-benefits', 'type' => 'page' ),
            ),
        ),
    );
}

function pks_admin_resolve_item_links( $item ) {
    $edit_url = '';
    $view_url = '';
    if ( 'page' === $item['type'] && ! empty( $item['slug'] ) ) {
        $pg = get_page_by_path( $item['slug'], OBJECT, 'page' );
        if ( $pg ) {
            $edit_url = admin_url( 'post.php?post=' . $pg->ID . '&action=edit' );
            $view_url = get_permalink( $pg->ID );
        } else {
            $edit_url = admin_url( 'edit.php?post_type=page' );
            $view_url = home_url( '/' . $item['slug'] . '/' );
        }
    } elseif ( 'group' === $item['type'] && ! empty( $item['group'] ) ) {
        $edit_url = admin_url( 'edit.php?post_type=pks_profile&pks_member_group=' . rawurlencode( $item['group'] ) );
        $view_url = ! empty( $item['route'] ) ? home_url( $item['route'] ) : home_url( '/general-members/' );
    } elseif ( 'admin' === $item['type'] && ! empty( $item['url'] ) ) {
        $edit_url = admin_url( $item['url'] );
    }
    return array( $edit_url, $view_url );
}

function pks_render_admin_section_dashboard( $menu_slug ) {
    if ( ! current_user_can( 'edit_pages' ) ) {
        wp_die( 'Unauthorized' );
    }
    $sections = pks_admin_menu_sections();
    if ( empty( $sections[ $menu_slug ] ) ) {
        return;
    }
    $sec = $sections[ $menu_slug ];
    ?>
    <div class="wrap">
        <h1 style="margin-bottom:6px;"><?php echo esc_html( $sec['title'] ); ?> — সম্পাদনা কেন্দ্র</h1>
        <p style="font-size:14px;color:#4a5560;margin-bottom:20px;"><?php echo esc_html( $sec['desc'] ); ?></p>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px;max-width:1180px;">
            <?php foreach ( $sec['items'] as $item ) :
                list( $edit_url, $view_url ) = pks_admin_resolve_item_links( $item );
                ?>
                <div style="background:#fff;border:1px solid #d5e5dc;border-radius:10px;padding:16px 18px;box-shadow:0 2px 6px rgba(14,94,64,0.06);">
                    <h2 style="margin:0 0 12px;font-size:15px;color:#0e5e40;"><?php echo esc_html( $item['label'] ); ?></h2>
                    <div style="display:flex;gap:8px;flex-wrap:wrap;">
                        <?php if ( $edit_url ) : ?>
                            <a href="<?php echo esc_url( $edit_url ); ?>" class="button button-primary">সম্পাদনা করুন</a>
                        <?php endif; ?>
                        <?php if ( $view_url ) : ?>
                            <a href="<?php echo esc_url( $view_url ); ?>" class="button button-secondary" target="_blank" rel="noopener">লাইভ দেখুন ↗</a>
                        <?php endif; ?>
                    </div>
                </div>
            <?php endforeach; ?>
        </div>
    </div>
    <?php
}

add_action( 'admin_menu', function () {
    $sections = pks_admin_menu_sections();
    foreach ( $sections as $slug => $sec ) {
        add_menu_page(
            $sec['title'],
            $sec['title'],
            'edit_pages',
            $slug,
            function () use ( $slug ) {
                pks_render_admin_section_dashboard( $slug );
            },
            $sec['icon'],
            $sec['pos']
        );
        add_submenu_page(
            $slug,
            $sec['title'] . ' — সব পাতা',
            'সব পাতা / ড্যাশবোর্ড',
            'edit_pages',
            $slug,
            function () use ( $slug ) {
                pks_render_admin_section_dashboard( $slug );
            }
        );
        foreach ( $sec['items'] as $idx => $item ) {
            list( $edit_url ) = pks_admin_resolve_item_links( $item );
            if ( ! $edit_url ) {
                continue;
            }
            $sub_slug = $slug . '-item-' . $idx;
            add_submenu_page(
                $slug,
                $item['label'],
                $item['label'],
                'edit_pages',
                $sub_slug,
                function () use ( $edit_url ) {
                    wp_safe_redirect( $edit_url );
                    exit;
                }
            );
        }
    }
}, 25 );

/**
 * Clean up redirect execution before headers are sent when clicking submenu shortcuts.
 */
add_action( 'admin_init', function () {
    if ( empty( $_GET['page'] ) || ! is_string( $_GET['page'] ) ) {
        return;
    }
    $page = sanitize_text_field( wp_unslash( $_GET['page'] ) );
    if ( ! preg_match( '/^(pks-menu-[a-z]+)-item-(\d+)$/', $page, $m ) ) {
        return;
    }
    $sections = pks_admin_menu_sections();
    $slug     = $m[1];
    $idx      = (int) $m[2];
    if ( empty( $sections[ $slug ]['items'][ $idx ] ) ) {
        return;
    }
    list( $edit_url ) = pks_admin_resolve_item_links( $sections[ $slug ]['items'][ $idx ] );
    if ( $edit_url ) {
        wp_safe_redirect( $edit_url );
        exit;
    }
} );
