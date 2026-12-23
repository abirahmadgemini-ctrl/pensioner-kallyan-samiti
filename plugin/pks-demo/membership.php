<?php
defined( 'ABSPATH' ) || exit;

function pks_membership_text() {
    $default = array(
        'eyebrow'      => 'অনলাইন সদস্য নিবন্ধন ফর্ম · OFFICIAL FORM',
        'heading'      => 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ — সদস্য নিবন্ধন ফর্ম',
        'demo'         => 'ধৈর্যসহকারে প্রতিটি ধাপ সঠিক ও পূর্ণাঙ্গ তথ্যের মাধ্যমে পূরণ করুন। জমাকৃত আবেদন অ্যাডমিন যাচাই ও অনুমোদনের পর আপনার সদস্য নম্বরসহ পাবলিক প্রোফাইল প্রকাশিত হবে। NID, PPO/ePPO, মোবাইল ও পেমেন্ট তথ্য শুধুমাত্র অভ্যন্তরীণ অ্যাডমিন যাচাইয়ের জন্য সংরক্ষিত থাকবে।',
        'step1'        => '১. ব্যক্তিগত তথ্য',
        'step2'        => '২. চাকরিসংক্রান্ত তথ্য',
        'step3'        => '৩. সমিতি সংক্রান্ত তথ্য',
        'step4'        => '৪. তথ্য প্রদানের ঘোষণা',
        'previous'     => '← পূর্ববর্তী ধাপ',
        'continue'     => 'পরবর্তী ধাপ →',
        'submit'       => 'আবেদন জমা দিন (Submit)',
        'complete'     => 'আপনার সদস্য আবেদন সফলভাবে গৃহীত হয়েছে! অ্যাডমিন পর্যালোচনার পর সদস্য তালিকা ও প্রোফাইলে যুক্ত হবে।',
    );
    return array_merge( $default, (array) get_option( 'pks_membership_text', array() ) );
}

function pks_build_public_profile_blocks( $info ) {
    $rows = array();
    if ( ! empty( $info['member_no'] ) ) {
        $rows[] = '<li><strong>সদস্যপদ নম্বর (Member ID):</strong> ' . esc_html( $info['member_no'] ) . '</li>';
    }
    if ( ! empty( $info['name_bn'] ) ) {
        $rows[] = '<li><strong>সদস্যের নাম (বাংলা):</strong> ' . esc_html( $info['name_bn'] ) . '</li>';
    }
    if ( ! empty( $info['name_en'] ) ) {
        $rows[] = '<li><strong>Full Name (English):</strong> ' . esc_html( $info['name_en'] ) . '</li>';
    }
    // Privacy: date of birth and full present address are never published;
    // only district/upazila are shown on the public profile.
    if ( ! empty( $info['district'] ) ) {
        $rows[] = '<li><strong>জেলা (District):</strong> ' . esc_html( $info['district'] ) . '</li>';
    }
    if ( ! empty( $info['upazila'] ) ) {
        $rows[] = '<li><strong>উপজেলা (Upazila):</strong> ' . esc_html( $info['upazila'] ) . '</li>';
    }
    if ( ! empty( $info['service_type'] ) ) {
        $rows[] = '<li><strong>চাকরির ধরন (Type of Service):</strong> ' . esc_html( $info['service_type'] ) . '</li>';
    }
    if ( ! empty( $info['employer'] ) ) {
        $rows[] = '<li><strong>অবসরকালীন দপ্তর (Office at Retirement):</strong> ' . esc_html( $info['employer'] ) . '</li>';
    }
    if ( ! empty( $info['tier'] ) ) {
        $rows[] = '<li><strong>সংগঠনে সদস্যপদ (Membership / Role):</strong> ' . esc_html( $info['tier'] ) . '</li>';
    }

    $bio_text = ! empty( $info['bio'] )
        ? $info['bio']
        : sprintf(
            '%s — পেনশনার কল্যাণ সমিতি, বাংলাদেশ-এর অনুমোদিত সদস্য (%s)।',
            ! empty( $info['name_bn'] ) ? $info['name_bn'] : ( ! empty( $info['name_en'] ) ? $info['name_en'] : 'সদস্য' ),
            ! empty( $info['tier'] ) ? $info['tier'] : 'সাধারণ সদস্য'
        );

    $html  = "<!-- wp:paragraph {\"className\":\"eyebrow\"} -->\n<p class=\"eyebrow\">অনুমোদিত সদস্য প্রোফাইল · VERIFIED MEMBER PROFILE</p>\n<!-- /wp:paragraph -->\n";
    $html .= "<!-- wp:paragraph -->\n<p>" . esc_html( $bio_text ) . "</p>\n<!-- /wp:paragraph -->\n";
    $html .= "<!-- wp:heading -->\n<h2 class=\"wp-block-heading\">সদস্য পরিচিতি ও পাবলিক তথ্য</h2>\n<!-- /wp:heading -->\n";
    $html .= "<!-- wp:list -->\n<ul class=\"wp-block-list\">" . implode( '', $rows ) . "</ul>\n<!-- /wp:list -->\n";
    $html .= "<!-- wp:paragraph -->\n<p><em>নোট: ব্যক্তিগত জন্মতারিখ, NID, PPO/ePPO নম্বর, মোবাইল, ইমেইল, রক্তের গ্রুপ, বর্তমান ও স্থায়ী ঠিকানা, উত্তরাধিকারী, পেমেন্ট তথ্য ও স্বাক্ষর প্রাইভেসি নীতিমালা অনুযায়ী গোপন রাখা হয়েছে।</em></p>\n<!-- /wp:paragraph -->\n";
    $html .= "<!-- wp:buttons -->\n<div class=\"wp-block-buttons\"><!-- wp:button --><div class=\"wp-block-button\"><a class=\"wp-block-button__link wp-element-button\" href=\"/members/\">← সদস্য তালিকায় ফিরুন</a></div><!-- /wp:button --></div>\n<!-- /wp:buttons -->";
    return $html;
}

function pks_generate_next_member_no() {
    global $wpdb;
    $year   = current_time( 'Y' );
    $prefix = 'PWAB-' . $year . '-';
    $max    = (int) get_option( 'pks_member_seq', 0 );

    $existing_nos = $wpdb->get_col(
        $wpdb->prepare(
            "SELECT meta_value FROM {$wpdb->postmeta} WHERE meta_key = %s AND meta_value LIKE %s",
            '_pks_member_no',
            $wpdb->esc_like( $prefix ) . '%'
        )
    );
    foreach ( (array) $existing_nos as $val ) {
        if ( preg_match( '/^PWAB-\d{4}-(\d+)$/', (string) $val, $m ) ) {
            $num = (int) $m[1];
            if ( $num > $max ) {
                $max = $num;
            }
        }
    }

    $next = $max + 1;
    update_option( 'pks_member_seq', $next, false );
    return $prefix . str_pad( (string) $next, 3, '0', STR_PAD_LEFT );
}

function pks_publish_approved_member( $profile_id, $custom_no = '', $group_slugs = array(), $override_dist = '', $override_upz = '' ) {
    global $wpdb;
    $post = get_post( $profile_id );
    if ( ! $post || 'pks_profile' !== $post->post_type ) {
        return '';
    }

    $existing_no = get_post_meta( $profile_id, '_pks_member_no', true );
    if ( '' !== $custom_no ) {
        $member_no = sanitize_text_field( $custom_no );
    } elseif ( ! empty( $existing_no ) ) {
        $member_no = $existing_no;
    } else {
        $member_no = pks_generate_next_member_no();
    }
    update_post_meta( $profile_id, '_pks_member_no', $member_no );

    $tier = get_post_meta( $profile_id, '_pks_member_tier', true ) ?: 'সাধারণ সদস্য';
    if ( ! get_post_meta( $profile_id, '_pks_member_tier', true ) ) {
        update_post_meta( $profile_id, '_pks_member_tier', $tier );
    }

    $valid_slugs = function_exists( 'pks_member_group_catalog' )
        ? array_keys( pks_member_group_catalog() )
        : array( 'member', 'committee', 'advisory', 'founder', 'divisional', 'district', 'upazila', 'citycorp', 'citycorp-north', 'citycorp-south' );

    if ( ! empty( $group_slugs ) && is_array( $group_slugs ) ) {
        $chosen = array_values( array_intersect( array_map( 'sanitize_text_field', $group_slugs ), $valid_slugs ) );
        if ( empty( $chosen ) ) {
            $chosen = array( 'member' );
        }
        wp_set_object_terms( $profile_id, $chosen, 'pks_member_group', false );
    } elseif ( ! has_term( $valid_slugs, 'pks_member_group', $profile_id ) ) {
        wp_set_object_terms( $profile_id, array( 'member' ), 'pks_member_group', false );
    }

    $name_bn      = get_post_meta( $profile_id, '_pks_member_name_bn', true );
    $dob          = get_post_meta( $profile_id, '_pks_member_dob', true );
    $present_addr = get_post_meta( $profile_id, '_pks_member_present_addr', true ) ?: get_post_meta( $profile_id, '_pks_member_district', true );
    $district     = trim( sanitize_text_field( (string) $override_dist ) ) ?: get_post_meta( $profile_id, '_pks_member_district', true );
    $upazila      = trim( sanitize_text_field( (string) $override_upz ) ) ?: get_post_meta( $profile_id, '_pks_member_upazila', true );
    if ( '' !== $upazila && function_exists( 'pks_resolve_upazila_entry' ) ) {
        $resolved_u = pks_resolve_upazila_entry( $upazila, $district );
        $upazila    = $resolved_u['bn'];
        if ( '' === $district && '' !== $resolved_u['dist'] ) {
            $district = $resolved_u['dist'];
        }
        update_post_meta( $profile_id, '_pks_member_upazila', $upazila );
    } elseif ( '' !== $override_upz ) {
        update_post_meta( $profile_id, '_pks_member_upazila', $upazila );
    }
    if ( '' === $district && function_exists( 'pks_extract_district' ) ) {
        $district = pks_extract_district( '', $present_addr );
    }
    if ( '' !== $district ) {
        update_post_meta( $profile_id, '_pks_member_district', $district );
    }
    if ( $district && function_exists( 'pks_district_to_division' ) ) {
        update_post_meta( $profile_id, '_pks_member_division', pks_district_to_division( $district, $present_addr ) );
    }
    $service_type = get_post_meta( $profile_id, '_pks_member_service_type', true );
    $employer     = get_post_meta( $profile_id, '_pks_member_employer', true );

    $content = pks_build_public_profile_blocks( array(
        'member_no'    => $member_no,
        'name_bn'      => $name_bn,
        'name_en'      => $post->post_title,
        'district'     => $district,
        'upazila'      => $upazila,
        'service_type' => $service_type,
        'employer'     => $employer,
        'tier'         => $tier,
    ) );
    $excerpt = sprintf(
        '%s · %s · %s',
        $member_no,
        $tier,
        $employer ?: ( $district ?: 'বাংলাদেশ' )
    );

    $post_name = $post->post_name;
    if ( '' === $post_name ) {
        $post_name = wp_unique_post_slug(
            sanitize_title( $post->post_title ?: $member_no ),
            $profile_id,
            'publish',
            $post->post_type,
            $post->post_parent
        );
    }

    $wpdb->update(
        $wpdb->posts,
        array(
            'post_status'  => 'publish',
            'post_name'    => $post_name,
            'post_content' => $content,
            'post_excerpt' => $excerpt,
        ),
        array( 'ID' => $profile_id )
    );
    clean_post_cache( $profile_id );

    return $member_no;
}

add_action( 'transition_post_status', function ( $new_status, $old_status, $post ) {
    static $running = false;
    if ( $running || 'publish' !== $new_status || 'publish' === $old_status ) {
        return;
    }
    if ( ! $post || 'pks_profile' !== $post->post_type ) {
        return;
    }
    $is_applicant = ! empty( get_post_meta( $post->ID, '_pks_member_nid', true ) )
        || ! empty( get_post_meta( $post->ID, '_pks_member_ref', true ) )
        || has_term( 'member', 'pks_member_group', $post->ID );
    if ( ! $is_applicant ) {
        return;
    }
    if ( empty( get_post_meta( $post->ID, '_pks_member_no', true ) ) ) {
        $running = true;
        pks_publish_approved_member( $post->ID );
        $running = false;
    }
}, 20, 3 );

add_action( 'admin_menu', function () {
    add_submenu_page(
        'edit.php?post_type=pks_profile',
        'সদস্য আবেদন যাচাই ও অনুমোদন',
        'Pending Requests',
        'manage_options',
        'pks-membership-requests',
        'pks_render_admin_requests_page'
    );
} );

add_action( 'admin_post_pks_export_csv', function () {
    if ( ! current_user_can( 'manage_options' ) ) {
        wp_die( 'Unauthorized' );
    }
    check_admin_referer( 'pks_export_csv' );
    $items = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => array( 'pending', 'publish' ),
        'posts_per_page' => 500,
        'orderby'        => 'date',
        'order'          => 'DESC',
    ) );
    header( 'Content-Type: text/csv; charset=utf-8' );
    header( 'Content-Disposition: attachment; filename="pks-members-' . gmdate( 'Ymd-His' ) . '.csv"' );
    // CSV formula-injection guard: applicant-supplied cells starting with
    // =, +, -, @, tab or CR would execute as formulas in spreadsheet apps,
    // so prefix them with a single quote to force plain text.
    $pks_csv_safe = function ( $v ) {
        $v = (string) $v;
        if ( '' !== $v && false !== strpos( "=+-@\t\r", $v[0] ) ) {
            return "'" . $v;
        }
        return $v;
    };
    $out = fopen( 'php://output', 'w' );
    fwrite( $out, "\xEF\xBB\xBF" );
    fputcsv( $out, array( 'Status', 'Ref Code', 'Member No', 'Name BN', 'Name EN', 'DOB', 'NID', 'Blood Group', 'Mobile/WhatsApp', 'Email', 'Present Address', 'Permanent Address', 'Service Type', 'Organization', 'Designation', 'Joining Date', 'Retirement Date', 'PPO/ePPO', 'Legal Heir', 'Heir Relation', 'Heir Mobile', 'Enrollment Date', 'Paid Amount', 'Payment Method', 'Sender/TxID', 'Voluntary Donation' ) );
    foreach ( $items as $item ) {
        $id = $item->ID;
        fputcsv( $out, array_map( $pks_csv_safe, array(
            $item->post_status,
            get_post_meta( $id, '_pks_member_ref', true ),
            get_post_meta( $id, '_pks_member_no', true ),
            get_post_meta( $id, '_pks_member_name_bn', true ),
            $item->post_title,
            get_post_meta( $id, '_pks_member_dob', true ),
            get_post_meta( $id, '_pks_member_nid', true ),
            get_post_meta( $id, '_pks_member_blood', true ),
            get_post_meta( $id, '_pks_member_mobile', true ),
            get_post_meta( $id, '_pks_member_email', true ),
            get_post_meta( $id, '_pks_member_present_addr', true ),
            get_post_meta( $id, '_pks_member_perm_addr', true ),
            get_post_meta( $id, '_pks_member_service_type', true ),
            get_post_meta( $id, '_pks_member_employer', true ),
            get_post_meta( $id, '_pks_member_desig', true ),
            get_post_meta( $id, '_pks_member_join_date', true ),
            get_post_meta( $id, '_pks_member_retire_date', true ),
            get_post_meta( $id, '_pks_member_ppo', true ),
            get_post_meta( $id, '_pks_member_heir_name', true ),
            get_post_meta( $id, '_pks_member_heir_rel', true ),
            get_post_meta( $id, '_pks_member_heir_mobile', true ),
            get_post_meta( $id, '_pks_member_enroll_date', true ),
            get_post_meta( $id, '_pks_member_paid', true ),
            get_post_meta( $id, '_pks_member_pay_method', true ),
            get_post_meta( $id, '_pks_member_pay_sender', true ),
            get_post_meta( $id, '_pks_member_donation_amt', true ),
        ) ) );
    }
    fclose( $out );
    exit;
} );

function pks_render_admin_requests_page() {
    if ( ! current_user_can( 'manage_options' ) ) {
        return;
    }

    $notice = '';
    if ( isset( $_POST['pks_action'], $_POST['profile_id'] ) ) {
        $profile_id = absint( $_POST['profile_id'] );
        check_admin_referer( 'pks_review_' . $profile_id );
        $post = get_post( $profile_id );
        if ( $post && 'pks_profile' === $post->post_type ) {
            if ( 'approve' === $_POST['pks_action'] ) {
                $custom_no   = ! empty( $_POST['member_no'] ) ? wp_unslash( $_POST['member_no'] ) : '';
                $group_slugs = ! empty( $_POST['pks_group_slugs'] ) ? array_map( 'sanitize_text_field', wp_unslash( (array) $_POST['pks_group_slugs'] ) ) : array();
                $ov_dist     = isset( $_POST['pks_req_district'] ) ? sanitize_text_field( wp_unslash( $_POST['pks_req_district'] ) ) : '';
                $ov_upz      = isset( $_POST['pks_req_upazila'] ) ? sanitize_text_field( wp_unslash( $_POST['pks_req_upazila'] ) ) : '';
                $member_no   = pks_publish_approved_member( $profile_id, $custom_no, $group_slugs, $ov_dist, $ov_upz );
                $notice      = 'অনুমোদিত ও প্রকাশিত: "' . esc_html( $post->post_title ) . '" (সদস্যপদ নম্বর: <strong>' . esc_html( $member_no ) . '</strong>)';
            } elseif ( 'trash' === $_POST['pks_action'] ) {
                wp_trash_post( $profile_id );
                $notice = 'আবেদনটি বাতিল/ট্র্যাশে পাঠানো হয়েছে: "' . esc_html( $post->post_title ) . '"';
            }
        }
    }

    $pending = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'pending',
        'posts_per_page' => 50,
        'orderby'        => 'date',
        'order'          => 'DESC',
    ) );
    $published = get_posts( array(
        'post_type'      => 'pks_profile',
        'post_status'    => 'publish',
        'posts_per_page' => 30,
        'orderby'        => 'date',
        'order'          => 'DESC',
        'tax_query'      => array(
            array( 'taxonomy' => 'pks_member_group', 'field' => 'slug', 'terms' => 'member' ),
        ),
    ) );
    $csv_url = wp_nonce_url( admin_url( 'admin-post.php?action=pks_export_csv' ), 'pks_export_csv' );
    ?>
    <div class="wrap">
        <h1>সদস্য আবেদন যাচাই ও অনুমোদন (Pending Requests &amp; Centralized Data)</h1>
        <p>সদস্য নিবন্ধন ফর্ম থেকে জমা হওয়া সব তথ্য এখানে একটি স্থানে সংরক্ষিত হয়। অনুমোদনের আগে NID, PPO/ePPO ও পেমেন্ট যাচাই করে <strong>Approve &amp; Publish</strong> চাপলে স্বয়ংক্রিয়ভাবে পাবলিক <a href="<?php echo esc_url( home_url( '/members/' ) ); ?>" target="_blank">সদস্য তালিকায়</a> যুক্ত হবে।</p>
        <p><a href="<?php echo esc_url( $csv_url ); ?>" class="button button-secondary">⬇ সব আবেদনের CSV ডাউনলোড করুন</a></p>

        <?php if ( $notice ) : ?>
            <div class="notice notice-success is-dismissible"><p><?php echo $notice; ?></p></div>
        <?php endif; ?>

        <h2>যাচাইয়ের অপেক্ষায় (Pending: <?php echo count( $pending ); ?>)</h2>
        <?php if ( empty( $pending ) ) : ?>
            <p>কোনো পেন্ডিং আবেদন নেই।</p>
        <?php else : ?>
            <table class="widefat fixed striped">
                <thead>
                    <tr>
                        <th style="width:64px">ছবি</th>
                        <th>আবেদনকারী ও রেফারেন্স</th>
                        <th>ব্যক্তিগত যাচাই (NID, মোবাইল, ঠিকানা)</th>
                        <th>চাকরি ও PPO/উত্তরাধিকারী</th>
                        <th>ফি ও পেমেন্ট তথ্য</th>
                        <th style="width:320px">অবস্থান ও অনুমোদন</th>
                    </tr>
                </thead>
                <tbody>
                <?php
                $req_catalog = function_exists( 'pks_member_group_catalog' ) ? pks_member_group_catalog() : array();
                foreach ( $pending as $item ) :
                    $pid     = $item->ID;
                    $name_bn = get_post_meta( $pid, '_pks_member_name_bn', true );
                    $ref     = get_post_meta( $pid, '_pks_member_ref', true );
                    $nid     = get_post_meta( $pid, '_pks_member_nid', true );
                    $blood   = get_post_meta( $pid, '_pks_member_blood', true );
                    $mobile  = get_post_meta( $pid, '_pks_member_mobile', true );
                    $email   = get_post_meta( $pid, '_pks_member_email', true );
                    $paddr   = get_post_meta( $pid, '_pks_member_present_addr', true );
                    $dist_v  = get_post_meta( $pid, '_pks_member_district', true );
                    $upz_v   = get_post_meta( $pid, '_pks_member_upazila', true );
                    $cur_grps = wp_get_object_terms( $pid, 'pks_member_group', array( 'fields' => 'slugs' ) );
                    if ( is_wp_error( $cur_grps ) || empty( $cur_grps ) ) {
                        $cur_grps = array( 'member' );
                    }
                    $srv     = get_post_meta( $pid, '_pks_member_service_type', true );
                    $emp     = get_post_meta( $pid, '_pks_member_employer', true );
                    $desig   = get_post_meta( $pid, '_pks_member_desig', true );
                    $ppo     = get_post_meta( $pid, '_pks_member_ppo', true );
                    $heir    = get_post_meta( $pid, '_pks_member_heir_name', true );
                    $paid    = get_post_meta( $pid, '_pks_member_paid', true );
                    $pmeth   = get_post_meta( $pid, '_pks_member_pay_method', true );
                    $psend   = get_post_meta( $pid, '_pks_member_pay_sender', true );
                    $sig_id  = (int) get_post_meta( $pid, '_pks_member_signature_id', true );
                    $thumb   = get_the_post_thumbnail( $pid, array( 52, 52 ) );
                ?>
                    <tr>
                        <td><?php echo $thumb ? $thumb : '—'; ?><?php if ( $sig_id ) : ?><br><small>স্বাক্ষর ✓</small><?php endif; ?></td>
                        <td><strong><?php echo esc_html( $item->post_title ); ?></strong><br><?php echo esc_html( $name_bn ); ?><br><code><?php echo esc_html( $ref ); ?></code></td>
                        <td><strong>NID:</strong> <?php echo esc_html( $nid ?: '—' ); ?> · <strong>রক্ত:</strong> <?php echo esc_html( $blood ?: '—' ); ?><br><strong>Tel/WA:</strong> <?php echo esc_html( $mobile ?: '—' ); ?><br><strong>Email:</strong> <?php echo esc_html( $email ?: '—' ); ?><br><small><?php echo esc_html( $paddr ); ?></small></td>
                        <td><strong><?php echo esc_html( $srv ); ?></strong> · <?php echo esc_html( $desig ); ?><br><?php echo esc_html( $emp ); ?><br><strong>PPO:</strong> <?php echo esc_html( $ppo ?: '—' ); ?><br><small>উত্তরাধিকারী: <?php echo esc_html( $heir ?: '—' ); ?></small></td>
                        <td><strong>ফি:</strong> <?php echo esc_html( $paid ); ?> টাকা<br><strong>মাধ্যম:</strong> <?php echo esc_html( $pmeth ); ?><br><strong>প্রেরক/TxID:</strong> <?php echo esc_html( $psend ); ?></td>
                        <td>
                            <form method="post" style="margin-bottom:6px;">
                                <?php wp_nonce_field( 'pks_review_' . $pid ); ?>
                                <input type="hidden" name="profile_id" value="<?php echo (int) $pid; ?>">
                                <input type="hidden" name="pks_action" value="approve">
                                <div style="display:flex;gap:4px;margin-bottom:5px;">
                                    <input type="text" name="pks_req_district" value="<?php echo esc_attr( $dist_v ); ?>" placeholder="জেলা" style="width:48%;font-size:12px;">
                                    <input type="text" name="pks_req_upazila" value="<?php echo esc_attr( $upz_v ); ?>" placeholder="উপজেলা" style="width:48%;font-size:12px;">
                                </div>
                                <?php if ( ! empty( $req_catalog ) ) : ?>
                                    <details style="margin-bottom:6px;background:#f8fbf9;border:1px solid #d5e5dc;border-radius:4px;padding:4px 6px;">
                                        <summary style="cursor:pointer;font-size:12px;font-weight:600;color:#0e5e40;">কমিটি ও মেনু অবস্থান নির্বাচন (সাধারণ সদস্য + ...)</summary>
                                        <div style="display:grid;grid-template-columns:1fr;gap:2px;margin-top:5px;font-size:11.5px;">
                                            <?php foreach ( $req_catalog as $rslug => $rinfo ) : ?>
                                                <label style="display:flex;align-items:center;gap:4px;">
                                                    <input type="checkbox" name="pks_group_slugs[]" value="<?php echo esc_attr( $rslug ); ?>" <?php checked( in_array( $rslug, $cur_grps, true ) ); ?>>
                                                    <span><?php echo esc_html( $rinfo['label'] ); ?></span>
                                                </label>
                                            <?php endforeach; ?>
                                        </div>
                                    </details>
                                <?php endif; ?>
                                <input type="text" name="member_no" placeholder="খালি রাখলে অটো নম্বর" style="width:155px;margin-bottom:4px;">
                                <?php submit_button( 'Approve & Auto-ID', 'primary small', 'submit', false ); ?>
                            </form>
                            <form method="post" style="display:inline-block;">
                                <?php wp_nonce_field( 'pks_review_' . $pid ); ?>
                                <input type="hidden" name="profile_id" value="<?php echo (int) $pid; ?>">
                                <input type="hidden" name="pks_action" value="trash">
                                <?php submit_button( 'Decline', 'delete small', 'submit', false ); ?>
                            </form>
                        </td>
                    </tr>
                <?php endforeach; ?>
                </tbody>
            </table>
        <?php endif; ?>

        <h2 style="margin-top:2rem;">অনুমোদিত সদস্য তালিকা (<?php echo count( $published ); ?>)</h2>
        <?php if ( $published ) : ?>
            <table class="widefat fixed striped">
                <thead><tr><th>সদস্য নং</th><th>নাম</th><th>জেলা</th><th>দপ্তর ও পদবি</th><th>প্রোফাইল</th></tr></thead>
                <tbody>
                <?php foreach ( $published as $pub ) : ?>
                    <tr>
                        <td><code><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_no', true ) ?: '—' ); ?></code></td>
                        <td><strong><?php echo esc_html( $pub->post_title ); ?></strong><br><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_name_bn', true ) ); ?></td>
                        <td><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_district', true ) ?: '—' ); ?></td>
                        <td><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_employer', true ) ?: '—' ); ?></td>
                        <td><a href="<?php echo esc_url( get_permalink( $pub->ID ) ); ?>" target="_blank">View Profile</a></td>
                    </tr>
                <?php endforeach; ?>
                </tbody>
            </table>
        <?php endif; ?>
    </div>
    <?php
}

function pks_handle_membership_submission() {
    if ( ! check_ajax_referer( 'pks_membership_submit', 'nonce', false ) ) {
        wp_send_json_error( array( 'message' => 'সিকিউরিটি যাচাই ব্যর্থ হয়েছে। পেজটি রিলোড করে আবার চেষ্টা করুন।' ), 403 );
    }

    // Honeypot: real applicants never see/fill this field; bots usually do.
    if ( ! empty( $_POST['pks_website_hp'] ) ) {
        wp_send_json_error( array( 'message' => 'আবেদনটি গ্রহণ করা যায়নি। পেজটি রিলোড করে আবার চেষ্টা করুন।' ), 400 );
    }

    // Rate limit: max 5 SUCCESSFUL submissions per IP per 10 minutes
    // (transient based, no external service needed). Only the check runs
    // here; the counter is incremented after validation passes and the
    // application is actually stored (see below), so honest applicants
    // who mistype a field are never locked out by their failed attempts.
    // Spam is still capped because only stored applications count, and
    // the honeypot/Turnstile above gate bots before this point.
    // REMOTE_ADDR only; forwarded headers are spoofable and not trusted.
    $pks_ip       = isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '';
    $pks_rl_key   = 'pks_mship_rl_' . md5( $pks_ip );
    $pks_rl_count = (int) get_transient( $pks_rl_key );
    if ( $pks_rl_count >= 5 ) {
        wp_send_json_error( array( 'message' => 'অল্প সময়ে অনেকবার আবেদন পাঠানো হয়েছে। অনুগ্রহ করে ১০ মিনিট পরে আবার চেষ্টা করুন।' ), 429 );
    }

    // Optional Cloudflare Turnstile: inactive until a secret key is set via
    // the PKS_TURNSTILE_SECRET constant or the pks_turnstile_secret option
    // (and the matching site key for the widget in the form render below).
    $pks_ts_secret = defined( 'PKS_TURNSTILE_SECRET' ) ? PKS_TURNSTILE_SECRET : get_option( 'pks_turnstile_secret', '' );
    if ( ! empty( $pks_ts_secret ) ) {
        $pks_ts_token = isset( $_POST['cf-turnstile-response'] ) ? sanitize_text_field( wp_unslash( $_POST['cf-turnstile-response'] ) ) : '';
        $pks_ts_ok    = false;
        if ( '' !== $pks_ts_token ) {
            $pks_ts_res = wp_remote_post( 'https://challenges.cloudflare.com/turnstile/v0/siteverify', array(
                'timeout' => 10,
                'body'    => array( 'secret' => $pks_ts_secret, 'response' => $pks_ts_token, 'remoteip' => $pks_ip ),
            ) );
            if ( ! is_wp_error( $pks_ts_res ) ) {
                $pks_ts_body = json_decode( wp_remote_retrieve_body( $pks_ts_res ), true );
                $pks_ts_ok   = ! empty( $pks_ts_body['success'] );
            }
        }
        if ( ! $pks_ts_ok ) {
            wp_send_json_error( array( 'message' => 'মানব যাচাই (captcha) ব্যর্থ হয়েছে। আবার চেষ্টা করুন।' ), 403 );
        }
    }

    $g = function ( $k, $is_email = false, $is_area = false ) {
        if ( ! isset( $_POST[ $k ] ) ) {
            return '';
        }
        $raw = wp_unslash( $_POST[ $k ] );
        if ( $is_email ) {
            return sanitize_email( $raw );
        }
        return $is_area ? sanitize_textarea_field( $raw ) : sanitize_text_field( $raw );
    };

    $email_top     = $g( 'email_top', true );
    $name_bn       = $g( 'name_bn' );
    $name_en       = $g( 'name_en' );
    $dob           = $g( 'dob' );
    $nid           = $g( 'nid' );
    $blood         = $g( 'blood' );
    $mobile        = $g( 'mobile' );
    $email         = $g( 'email', true ) ?: $email_top;
    $present_addr  = $g( 'present_address', false, true );
    $perm_addr     = $g( 'permanent_address', false, true );
    $raw_district  = trim( (string) $g( 'district' ) );
    $raw_upazila   = trim( (string) $g( 'upazila' ) );
    $addr_combined = trim( $present_addr . ' ' . $perm_addr );
    $upazila       = $raw_upazila;
    $district      = $raw_district;
    $pks_known_districts = function_exists( 'pks_all_districts_flat' )
        ? (array) pks_all_districts_flat()
        : explode( '|', 'ঢাকা|চট্টগ্রাম|রাজশাহী|খুলনা|সিলেট|বরিশাল|রংপুর|ময়মনসিংহ|কুমিল্লা|গাজীপুর|নারায়ণগঞ্জ|টাঙ্গাইল|ফরিদপুর|যশোর|বগুড়া|দিনাজপুর|কক্সবাজার|নোয়াখালী|পাবনা|কুষ্টিয়া|পিরোজপুর|বাংলাদেশের বাইরে' );
    if ( '' === $district && function_exists( 'pks_extract_district' ) ) {
        $district = pks_extract_district( '', $addr_combined );
    }
    // An extracted/typed value that is not a known district must not block
    // the application by itself: treat it as empty so the upazila-based
    // resolution below still gets its chance. If nothing resolves, the
    // validation block returns a clear error (no silent Dhaka default).
    if ( '' !== $district && ! in_array( $district, $pks_known_districts, true ) ) {
        $district = '';
    }
    if ( '' === $upazila && '' !== $addr_combined && function_exists( 'pks_all_upazilas_list' ) ) {
        foreach ( pks_all_upazilas_list() as $ucand ) {
            $u_bn   = trim( (string) ( $ucand['bn'] ?? '' ) );
            $u_dist = trim( (string) ( $ucand['dist'] ?? '' ) );
            if ( '' !== $u_bn && false !== mb_stripos( $addr_combined, $u_bn ) ) {
                if ( '' === $district || '' === $u_dist || $district === $u_dist ) {
                    $upazila = $u_bn;
                    if ( '' === $district && '' !== $u_dist ) {
                        $district = $u_dist;
                    }
                    break;
                }
            }
        }
    } elseif ( '' !== $upazila && function_exists( 'pks_resolve_upazila_entry' ) ) {
        $res_u    = pks_resolve_upazila_entry( $upazila, $district );
        $upazila  = $res_u['bn'];
        $district = $district ?: $res_u['dist'];
    }
    // No silent default district: an empty/unknown district is rejected in
    // the validation block below (extraction from the address above is OK).
    $division = function_exists( 'pks_district_to_division' ) ? pks_district_to_division( $district, $present_addr ) : '';
    $service_type  = $g( 'service_type' );
    $employer      = $g( 'employer' );
    $desig         = $g( 'designation' );
    $join_date     = $g( 'joining_date' );
    $retire_date   = $g( 'retirement_date' );
    $ppo           = $g( 'ppo_number' );
    $heir_name     = $g( 'heir_name' );
    $heir_rel      = $g( 'heir_relation' );
    $heir_mobile   = $g( 'heir_mobile' );
    $enroll_date   = $g( 'enrollment_date' );
    $agree_const   = $g( 'agree_constitution' );
    $agree_disc    = $g( 'agree_discipline' );
    $agree_fee     = $g( 'agree_fee' );
    $paid_amount   = $g( 'paid_amount' );
    $pay_method    = $g( 'payment_method' );
    $pay_sender    = $g( 'payment_sender' );
    $vol_donate    = $g( 'voluntary_donate' );
    $donate_amt    = $g( 'donation_amount' );
    $tier          = $g( 'category' ) ?: 'সাধারণ সদস্য';

    if ( '' === $name_bn || '' === $name_en || '' === $nid || '' === $mobile || '' === $employer || '' === $ppo ) {
        wp_send_json_error( array( 'message' => 'অনুগ্রহ করে সকল তারকাচিহ্নিত (*) বাধ্যতামূলক ঘর পূরণ করুন।' ), 400 );
    }

    // ---- Server-side format validation (client checks are not trusted) ----
    $pks_bn_digits = function ( $v ) {
        return strtr( (string) $v, array( '০' => '0', '১' => '1', '২' => '2', '৩' => '3', '৪' => '4', '৫' => '5', '৬' => '6', '৭' => '7', '৮' => '8', '৯' => '9' ) );
    };
    $pks_norm_phone = function ( $v ) use ( $pks_bn_digits ) {
        $v = preg_replace( '/[\s\-()]+/', '', $pks_bn_digits( trim( (string) $v ) ) );
        // Accept international form: +8801XXXXXXXXX / 8801XXXXXXXXX -> 01XXXXXXXXX.
        if ( preg_match( '/^\+?880(1[3-9]\d{8})$/', $v, $m ) ) {
            return '0' . $m[1];
        }
        return $v;
    };
    $mobile = $pks_norm_phone( $mobile );
    if ( ! preg_match( '/^01[3-9]\d{8}$/', $mobile ) ) {
        wp_send_json_error( array( 'message' => 'সঠিক ১১ ডিজিটের মোবাইল নম্বর দিন (01 দিয়ে শুরু)।' ), 400 );
    }
    if ( '' !== $heir_mobile ) {
        $heir_mobile = $pks_norm_phone( $heir_mobile );
        if ( ! preg_match( '/^01[3-9]\d{8}$/', $heir_mobile ) ) {
            wp_send_json_error( array( 'message' => 'উত্তরাধিকারীর সঠিক ১১ ডিজিটের মোবাইল নম্বর দিন (01 দিয়ে শুরু)।' ), 400 );
        }
    }
    $nid = preg_replace( '/[\s\-]+/', '', $pks_bn_digits( $nid ) );
    if ( ! preg_match( '/^(\d{10}|\d{13}|\d{17})$/', $nid ) ) {
        wp_send_json_error( array( 'message' => 'সঠিক NID নম্বর দিন (১০, ১৩ অথবা ১৭ ডিজিট)।' ), 400 );
    }
    $pks_raw_email = isset( $_POST['email'] ) ? trim( (string) wp_unslash( $_POST['email'] ) ) : '';
    if ( '' === $pks_raw_email && isset( $_POST['email_top'] ) ) {
        $pks_raw_email = trim( (string) wp_unslash( $_POST['email_top'] ) );
    }
    if ( '' !== $pks_raw_email && ! is_email( $pks_raw_email ) ) {
        wp_send_json_error( array( 'message' => 'সঠিক ইমেইল ঠিকানা দিন।' ), 400 );
    }
    foreach ( array( 'paid_amount' => $paid_amount, 'donation_amount' => $donate_amt ) as $pks_amt_key => $pks_amt_val ) {
        if ( '' !== trim( (string) $pks_amt_val ) ) {
            $pks_amt_norm = str_replace( ',', '', $pks_bn_digits( trim( (string) $pks_amt_val ) ) );
            if ( ! is_numeric( $pks_amt_norm ) || (float) $pks_amt_norm < 0 ) {
                wp_send_json_error( array( 'message' => 'টাকার পরিমাণ শুধু সংখ্যায় লিখুন।' ), 400 );
            }
            if ( 'paid_amount' === $pks_amt_key ) {
                $paid_amount = $pks_amt_norm;
            } else {
                $donate_amt = $pks_amt_norm;
            }
        }
    }
    // Consent is mandatory on the server too, not only in the browser.
    if ( 'হ্যাঁ' !== $agree_const || 'হ্যাঁ' !== $agree_disc || 'হ্যাঁ' !== $agree_fee ) {
        wp_send_json_error( array( 'message' => 'গঠনতন্ত্র, শৃঙ্খলাবিধি ও ফি সংক্রান্ত তিনটি সম্মতিতেই “হ্যাঁ” নির্বাচন করা বাধ্যতামূলক।' ), 400 );
    }
    // Category whitelist: the form has no category field, so only the known
    // membership tiers are accepted; anything else is rejected, not stored.
    $pks_allowed_tiers = array( 'সাধারণ সদস্য', 'আজীবন সদস্য' );
    if ( ! in_array( $tier, $pks_allowed_tiers, true ) ) {
        wp_send_json_error( array( 'message' => 'সদস্যপদের ধরন সঠিক নয়।' ), 400 );
    }
    // District must resolve to a known district (typed, extracted from the
    // address, or via upazila); never silently default to Dhaka.
    if ( ( '' === $district || ! in_array( $district, $pks_known_districts, true ) ) && '' !== $upazila && function_exists( 'pks_resolve_upazila_entry' ) ) {
        // Last chance: resolve the district from the upazila alone.
        $pks_retry = pks_resolve_upazila_entry( $upazila, '' );
        if ( ! empty( $pks_retry['dist'] ) && in_array( $pks_retry['dist'], $pks_known_districts, true ) ) {
            $district = $pks_retry['dist'];
            $upazila  = $pks_retry['bn'] ?: $upazila;
            $division = function_exists( 'pks_district_to_division' ) ? pks_district_to_division( $district, $present_addr ) : $division;
        }
    }
    if ( '' === $district || ! in_array( $district, $pks_known_districts, true ) ) {
        wp_send_json_error( array( 'message' => 'আপনার জেলা শনাক্ত করা যায়নি। বর্তমান ঠিকানায় জেলার নাম স্পষ্টভাবে লিখে আবার চেষ্টা করুন।' ), 400 );
    }

    // Validate uploads BEFORE creating the pending profile, so a bad photo/
    // signature returns a clear error instead of being silently dropped.
    $pks_validate_upload = function ( $field_name, $label_bn ) {
        if ( empty( $_FILES[ $field_name ]['name'] ) ) {
            return; // Optional field, nothing submitted.
        }
        if ( ! empty( $_FILES[ $field_name ]['error'] ) ) {
            wp_send_json_error( array( 'message' => $label_bn . ' আপলোড ব্যর্থ হয়েছে। আবার চেষ্টা করুন।' ), 400 );
        }
        if ( (int) $_FILES[ $field_name ]['size'] > 10 * 1024 * 1024 ) {
            wp_send_json_error( array( 'message' => $label_bn . ' ফাইলটি ১০ MB-এর বেশি বড়। ছোট ফাইল দিন।' ), 400 );
        }
        $check = wp_check_filetype_and_ext( $_FILES[ $field_name ]['tmp_name'], $_FILES[ $field_name ]['name'], array(
            'jpg|jpeg|jpe' => 'image/jpeg',
            'png'          => 'image/png',
            'webp'         => 'image/webp',
        ) );
        if ( empty( $check['ext'] ) || empty( $check['type'] ) ) {
            wp_send_json_error( array( 'message' => $label_bn . ' শুধু JPG, PNG অথবা WebP ছবি গ্রহণযোগ্য।' ), 400 );
        }
    };
    $pks_validate_upload( 'photo', 'ছবি' );
    $pks_validate_upload( 'signature', 'স্বাক্ষর' );

    // Unique reference code: large random suffix, checked against the DB
    // with retries so two applicants never share a reference.
    global $wpdb;
    $ref_code = '';
    for ( $pks_ref_try = 0; $pks_ref_try < 10; $pks_ref_try++ ) {
        $pks_candidate = 'PWAB-' . gmdate( 'ymd' ) . '-' . strtoupper( wp_generate_password( 8, false ) );
        $pks_ref_taken = $wpdb->get_var( $wpdb->prepare(
            "SELECT meta_value FROM {$wpdb->postmeta} WHERE meta_key = %s AND meta_value = %s LIMIT 1",
            '_pks_member_ref',
            $pks_candidate
        ) );
        if ( ! $pks_ref_taken ) {
            $ref_code = $pks_candidate;
            break;
        }
    }
    if ( '' === $ref_code ) {
        wp_send_json_error( array( 'message' => 'আবেদনটি এই মুহূর্তে গ্রহণ করা যায়নি। আবার চেষ্টা করুন।' ), 500 );
    }
    $summary  = sprintf( '%s · %s · %s', $tier, $district, $desig ?: $employer );
    $content  = pks_build_public_profile_blocks( array(
        'name_bn'      => $name_bn,
        'name_en'      => $name_en,
        'district'     => $district,
        'upazila'      => $upazila,
        'service_type' => $service_type,
        'employer'     => $employer,
        'tier'         => $tier,
    ) );

    $profile_id = wp_insert_post( wp_slash( array(
        'post_type'    => 'pks_profile',
        'post_status'  => 'pending',
        'post_title'   => $name_en,
        'post_excerpt' => $summary,
        'post_content' => $content,
        'meta_input'   => array(
            '_pks_member_ref'          => $ref_code,
            '_pks_member_name_bn'      => $name_bn,
            '_pks_member_dob'          => $dob,
            '_pks_member_nid'          => $nid,
            '_pks_member_blood'        => $blood,
            '_pks_member_mobile'       => $mobile,
            '_pks_member_email'        => $email,
            '_pks_member_present_addr' => $present_addr,
            '_pks_member_perm_addr'    => $perm_addr,
            '_pks_member_district'     => $district,
            '_pks_member_upazila'      => $upazila,
            '_pks_member_division'     => $division,
            '_pks_member_service_type' => $service_type,
            '_pks_member_employer'     => $employer,
            '_pks_member_desig'        => $desig,
            '_pks_member_join_date'    => $join_date,
            '_pks_member_retire_date'  => $retire_date,
            '_pks_member_ppo'          => $ppo,
            '_pks_member_heir_name'    => $heir_name,
            '_pks_member_heir_rel'     => $heir_rel,
            '_pks_member_heir_mobile'  => $heir_mobile,
            '_pks_member_enroll_date'  => $enroll_date,
            '_pks_member_agree_const'  => $agree_const,
            '_pks_member_agree_disc'   => $agree_disc,
            '_pks_member_agree_fee'    => $agree_fee,
            '_pks_member_paid'         => $paid_amount,
            '_pks_member_pay_method'   => $pay_method,
            '_pks_member_pay_sender'   => $pay_sender,
            '_pks_member_vol_donate'   => $vol_donate,
            '_pks_member_donation_amt' => $donate_amt,
            '_pks_member_tier'         => $tier,
        ),
    ) ), true );

    if ( is_wp_error( $profile_id ) ) {
        wp_send_json_error( array( 'message' => $profile_id->get_error_message() ), 500 );
    }

    wp_set_object_terms( $profile_id, array( 'member' ), 'pks_member_group', false );

    // Uploads were pre-validated above; if storing one still fails, roll
    // back the pending profile and tell the applicant instead of silently
    // accepting an application without its photo/signature.
    $handle_img = function ( $field_name, $label_bn, $is_thumb = false ) use ( $profile_id ) {
        if ( empty( $_FILES[ $field_name ]['name'] ) ) {
            return;
        }
        require_once ABSPATH . 'wp-admin/includes/file.php';
        require_once ABSPATH . 'wp-admin/includes/media.php';
        require_once ABSPATH . 'wp-admin/includes/image.php';
        $att_id = media_handle_upload( $field_name, $profile_id );
        if ( is_wp_error( $att_id ) ) {
            wp_delete_post( $profile_id, true );
            wp_send_json_error( array( 'message' => $label_bn . ' সংরক্ষণ করা যায়নি, তাই আবেদনটি জমা হয়নি। আবার চেষ্টা করুন।' ), 500 );
        }
        if ( $is_thumb ) {
            set_post_thumbnail( $profile_id, $att_id );
        } else {
            update_post_meta( $profile_id, '_pks_member_signature_id', $att_id );
        }
    };
    $handle_img( 'photo', 'ছবি', true );
    $handle_img( 'signature', 'স্বাক্ষর', false );

    // Count only now: validation passed and the application is stored.
    set_transient( $pks_rl_key, $pks_rl_count + 1, 10 * MINUTE_IN_SECONDS );

    $admin_email = get_option( 'admin_email' );
    if ( is_email( $admin_email ) ) {
        @wp_mail(
            $admin_email,
            sprintf( '[সদস্য আবেদন %s] %s (%s)', $ref_code, $name_bn, $name_en ),
            sprintf( "নতুন সদস্য নিবন্ধন আবেদন জমা হয়েছে।\nরেফারেন্স: %s\nনাম: %s (%s)\nমোবাইল: %s\nদপ্তর: %s\nপেমেন্ট: %s টাকা (%s)\n\nঅ্যাডমিন প্যানেল থেকে যাচাই করে অনুমোদন করুন:\n%s", $ref_code, $name_bn, $name_en, $mobile, $employer, $paid_amount, $pay_method, admin_url( 'edit.php?post_type=pks_profile&page=pks-membership-requests' ) )
        );
    }

    $labels = pks_membership_text();
    wp_send_json_success( array(
        'reference' => $ref_code,
        'message'   => $labels['complete'],
    ) );
}
add_action( 'wp_ajax_pks_submit_membership', 'pks_handle_membership_submission' );
add_action( 'wp_ajax_nopriv_pks_submit_membership', 'pks_handle_membership_submission' );

function pks_render_membership() {
    wp_enqueue_script( 'pks-membership', plugins_url( 'membership.js', __FILE__ ), array(), '3.0.3', true );
    wp_enqueue_style( 'pks-membership', plugins_url( 'membership.css', __FILE__ ), array(), '3.0.0' );
    $id        = wp_unique_id( 'pks-membership-' );
    $labels    = pks_membership_text();
    $districts = function_exists( 'pks_all_districts_flat' ) ? pks_all_districts_flat() : explode( '|', 'ঢাকা|চট্টগ্রাম|রাজশাহী|খুলনা|সিলেট|বরিশাল|রংপুর|ময়মনসিংহ|কুমিল্লা|গাজীপুর|নারায়ণগঞ্জ|টাঙ্গাইল|ফরিদপুর|যশোর|বগুড়া|দিনাজপুর|কক্সবাজার|নোয়াখালী|পাবনা|কুষ্টিয়া|পিরোজপুর|বাংলাদেশের বাইরে' );
    $bloods    = array( 'A+', 'A−', 'B+', 'B−', 'AB+', 'AB−', 'O+', 'O−' );
    $pay_opts  = array( 'বিকাশ (bKash)', 'রকেট (Rocket)', 'ব্যাংক ট্রান্সফার (Bank Transfer)', 'নগদ অর্থ (Cash)' );
    ob_start();
    ?>
    <section class="pks-membership" aria-labelledby="<?php echo esc_attr( $id ); ?>" data-pks-membership data-ajax-url="<?php echo esc_url( admin_url( 'admin-ajax.php' ) ); ?>" data-nonce="<?php echo esc_attr( wp_create_nonce( 'pks_membership_submit' ) ); ?>">
        <div class="pks-membership-head">
            <span class="eyebrow"><?php echo esc_html( $labels['eyebrow'] ); ?></span>
            <a class="pks-instruction-btn" href="<?php echo esc_url( home_url( '/membership-instructions/' ) ); ?>">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
                নির্দেশনা
            </a>
            <h2 id="<?php echo esc_attr( $id ); ?>"><?php echo esc_html( $labels['heading'] ); ?></h2>
            <p class="pks-demo-message"><?php echo esc_html( $labels['demo'] ); ?></p>
        </div>

        <noscript><p>ফর্মটি পূরণ করতে দয়া করে ব্রাউজারে JavaScript চালু করুন।</p></noscript>

        <form data-flow hidden enctype="multipart/form-data" novalidate>
            <input type="hidden" name="district" value="<?php echo esc_attr( isset( $_GET['district'] ) ? sanitize_text_field( wp_unslash( $_GET['district'] ) ) : '' ); ?>">
            <input type="hidden" name="upazila" value="<?php echo esc_attr( isset( $_GET['upazila'] ) ? sanitize_text_field( wp_unslash( $_GET['upazila'] ) ) : '' ); ?>">
            <?php // Honeypot: hidden from people, bots tend to fill it. ?>
            <div aria-hidden="true" style="position:absolute;left:-9999px;top:-9999px;height:0;overflow:hidden;">
                <label>Website<input type="text" name="pks_website_hp" value="" tabindex="-1" autocomplete="off"></label>
            </div>
            <?php
            $pks_ts_site_key = defined( 'PKS_TURNSTILE_SITE_KEY' ) ? PKS_TURNSTILE_SITE_KEY : get_option( 'pks_turnstile_site_key', '' );
            if ( ! empty( $pks_ts_site_key ) ) :
                wp_enqueue_script( 'cf-turnstile', 'https://challenges.cloudflare.com/turnstile/v0/api.js', array(), null, true );
                ?>
                <div class="cf-turnstile" data-sitekey="<?php echo esc_attr( $pks_ts_site_key ); ?>"></div>
            <?php endif; ?>
            <ol class="pks-steps" aria-label="আবেদনের ৩টি ধাপ">
                <?php
                $bn_nums = array( '১', '২', '৩' );
                foreach ( array( 'step1', 'step2', 'step3' ) as $idx => $skey ) :
                    $step_text = preg_replace( '/^[০-৯0-9]+\.\s*/u', '', $labels[ $skey ] );
                    ?>
                    <li data-step-indicator <?php echo 0 === $idx ? 'aria-current="step"' : ''; ?>>
                        <span class="pks-step-num" aria-hidden="true"><?php echo esc_html( $bn_nums[ $idx ] ); ?></span>
                        <span class="pks-step-label"><?php echo esc_html( $step_text ); ?></span>
                    </li>
                <?php endforeach; ?>
            </ol>

            <!-- ধাপ ১: পেনশনভোগীর ব্যক্তিগত তথ্য -->
            <fieldset data-step class="pks-gforms-step">
                <div class="pks-gforms-header-card">
                    <legend class="pks-gforms-banner" tabindex="-1">পেনশনভোগীর ব্যক্তিগত তথ্য / Personal Information of the Pension Beneficiary</legend>
                    <div class="pks-gforms-intro">
                        <p>এই অংশে পেনশনভোগীর ব্যক্তিগত ও প্রয়োজনীয় তথ্য প্রদান করার জন্য অনুরোধ করা হচ্ছে। অনুগ্রহ করে প্রতিটি তথ্য সঠিক, পূর্ণাঙ্গ ও নির্ভুলভাবে প্রদান করুন এবং ফর্ম জমা দেওয়ার আগে তথ্যগুলো পুনরায় যাচাই করে নিন।</p>
                    </div>
                </div>
                <div class="pks-fields pks-fields-single">
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-name_bn' ); ?>">
                            <span class="pks-label-bn">পেনশনভোগীর পূর্ণ নাম (বাংলা) <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Full Name of the Pension Beneficiary (in Bangla)</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-name_bn' ); ?>" name="name_bn" type="text" required data-review-label="পেনশনভোগীর পূর্ণ নাম (বাংলা)">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-name_en' ); ?>">
                            <span class="pks-label-bn">পেনশনভোগীর পূর্ণ নাম (ইংরেজি) <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Full Name of the Pension Beneficiary (in English)</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-name_en' ); ?>" name="name_en" type="text" required data-review-label="পেনশনভোগীর পূর্ণ নাম (ইংরেজি)">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-dob' ); ?>">
                            <span class="pks-label-bn">পেনশনারের জন্ম তারিখ <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Date of Birth of the Pension Beneficiary</span>
                        </label>
                        <span class="pks-date-sublabel">Date</span>
                        <input id="<?php echo esc_attr( $id . '-dob' ); ?>" name="dob" type="date" required class="pks-input-date" data-review-label="পেনশনারের জন্ম তারিখ">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-nid' ); ?>">
                            <span class="pks-label-bn">জাতীয় পরিচয়পত্র নম্বর (ইংরেজি অঙ্কে) <span class="pks-req">*</span></span>
                            <span class="pks-label-en">National ID (NID) Number (in English Digits)</span>
                        </label>
                        <small class="pks-hint">নির্দেশনা: অনুগ্রহ করে সংখ্যাটি ইংরেজি অঙ্কে লিখুন।</small>
                        <input id="<?php echo esc_attr( $id . '-nid' ); ?>" name="nid" type="text" inputmode="numeric" required pattern="[0-9]{10,17}" class="pks-input-short" data-review-label="জাতীয় পরিচয়পত্র নম্বর (ইংরেজি অঙ্কে)">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">রক্তের গ্রুপ <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Blood Group</span>
                        </span>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="রক্তের গ্রুপ">
                            <?php foreach ( $bloods as $bidx => $b ) : ?>
                                <label class="pks-radio-row">
                                    <input type="radio" name="blood" value="<?php echo esc_attr( $b ); ?>" <?php echo 0 === $bidx ? 'required' : ''; ?> data-review-label="রক্তের গ্রুপ">
                                    <span><?php echo esc_html( $b ); ?></span>
                                </label>
                            <?php endforeach; ?>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-mobile' ); ?>">
                            <span class="pks-label-bn">মোবাইল / হোয়াটসঅ্যাপ নম্বর <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Mobile / WhatsApp Number</span>
                        </label>
                        <small class="pks-hint">নির্দেশনা: অনুগ্রহ করে নম্বরটি ইংরেজি অঙ্কে লিখুন এবং অবশ্যই এমন একটি মোবাইল নম্বর প্রদান করুন, যেটিতে WhatsApp অ্যাকাউন্ট চালু রয়েছে।</small>
                        <input id="<?php echo esc_attr( $id . '-mobile' ); ?>" name="mobile" type="tel" required pattern="(?:(?:\+?880)|0)1[3-9][0-9]{8}" class="pks-input-short" data-review-label="মোবাইল / হোয়াটসঅ্যাপ নম্বর">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-email' ); ?>">
                            <span class="pks-label-bn">ই-মেইল ঠিকানা <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Email Address</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-email' ); ?>" name="email" type="email" required data-review-label="ই-মেইল ঠিকানা">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-present_address' ); ?>">
                            <span class="pks-label-bn">বর্তমান ডাকযোগাযোগের ঠিকানা <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Present Postal Address</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-present_address' ); ?>" name="present_address" type="text" required class="pks-input-wide" data-review-label="বর্তমান ডাকযোগাযোগের ঠিকানা">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-permanent_address' ); ?>">
                            <span class="pks-label-bn">স্থায়ী ঠিকানা <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Permanent Address</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-permanent_address' ); ?>" name="permanent_address" type="text" required class="pks-input-wide" data-review-label="স্থায়ী ঠিকানা">
                    </div>
                </div>
            </fieldset>

            <!-- ধাপ ২: পেনশনভোগীর চাকরিসংক্রান্ত তথ্য -->
            <fieldset data-step hidden class="pks-gforms-step">
                <div class="pks-gforms-header-card">
                    <legend class="pks-gforms-banner" tabindex="-1">পেনশনভোগীর চাকরিসংক্রান্ত তথ্য / Service-Related Information of the Pension Beneficiary</legend>
                    <div class="pks-gforms-intro">
                        <p>এই অংশে পেনশনভোগীর চাকরিতে যোগদান, কর্মরত দপ্তর/প্রতিষ্ঠান, চাকরির ধরন এবং অবসরসংক্রান্ত প্রয়োজনীয় তথ্য প্রদান করার জন্য অনুরোধ করা হচ্ছে। অনুগ্রহ করে সংশ্লিষ্ট সরকারি/দাপ্তরিক নথি অনুযায়ী তথ্যগুলো সঠিকভাবে পূরণ করুন এবং Submit করার আগে পুনরায় যাচাই করে নিন।</p>
                    </div>
                </div>
                <div class="pks-fields pks-fields-single">
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">চাকরির ধরন <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Type of Service</span>
                        </span>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="চাকরির ধরন">
                            <label class="pks-radio-row">
                                <input type="radio" name="service_type" value="Military" required data-review-label="চাকরির ধরন">
                                <span>Military</span>
                            </label>
                            <label class="pks-radio-row">
                                <input type="radio" name="service_type" value="Civilian" data-review-label="চাকরির ধরন">
                                <span>Civilian</span>
                            </label>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-employer' ); ?>">
                            <span class="pks-label-bn">অবসরকালীন দপ্তর/প্রতিষ্ঠানের নাম <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Name of the Office/Organization at the Time of Retirement</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-employer' ); ?>" name="employer" type="text" required data-review-label="অবসরকালীন দপ্তর/প্রতিষ্ঠানের নাম">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-designation' ); ?>">
                            <span class="pks-label-bn">অবসরের সময়কার পদবি <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Designation at the Time of Retirement</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-designation' ); ?>" name="designation" type="text" required data-review-label="অবসরের সময়কার পদবি">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-joining_date' ); ?>">
                            <span class="pks-label-bn">চাকরিতে যোগদানের তারিখ <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Date of Joining the Service</span>
                        </label>
                        <span class="pks-date-sublabel">Date</span>
                        <input id="<?php echo esc_attr( $id . '-joining_date' ); ?>" name="joining_date" type="date" required class="pks-input-date" data-review-label="চাকরিতে যোগদানের তারিখ">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-retirement_date' ); ?>">
                            <span class="pks-label-bn">চাকরি থেকে চূড়ান্ত অবসরের তারিখ <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Date of Final Retirement from Service</span>
                        </label>
                        <span class="pks-date-sublabel">Date</span>
                        <input id="<?php echo esc_attr( $id . '-retirement_date' ); ?>" name="retirement_date" type="date" required class="pks-input-date" data-review-label="চাকরি থেকে চূড়ান্ত অবসরের তারিখ">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-ppo_number' ); ?>">
                            <span class="pks-label-bn">পিপিও/ইপিপিও নম্বর <span class="pks-req">*</span></span>
                            <span class="pks-label-en">PPO/ePPO Number</span>
                        </label>
                        <small class="pks-hint">নির্দেশনা: অনুগ্রহ করে সংখ্যাটি ইংরেজি অঙ্কে লিখুন।</small>
                        <input id="<?php echo esc_attr( $id . '-ppo_number' ); ?>" name="ppo_number" type="text" required class="pks-input-short" data-review-label="পিপিও/ইপিপিও নম্বর">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-heir_name' ); ?>">
                            <span class="pks-label-bn">পেনশনভোগীর উত্তরাধিকারীর নাম <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Name of the Pension Beneficiary’s Legal Heir</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-heir_name' ); ?>" name="heir_name" type="text" required data-review-label="পেনশনভোগীর উত্তরাধিকারীর নাম">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-heir_relation' ); ?>">
                            <span class="pks-label-bn">পেনশনভোগীর উত্তরাধিকারীর সঙ্গে সম্পর্ক <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Relationship with the Pension Beneficiary</span>
                        </label>
                        <input id="<?php echo esc_attr( $id . '-heir_relation' ); ?>" name="heir_relation" type="text" required data-review-label="পেনশনভোগীর উত্তরাধিকারীর সঙ্গে সম্পর্ক">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-heir_mobile' ); ?>">
                            <span class="pks-label-bn">পেনশনভোগীর উত্তরাধিকারীর মোবাইল নম্বর <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Mobile Number of the Pension Beneficiary’s Legal Heir</span>
                        </label>
                        <small class="pks-hint">নির্দেশনা: আপনার অনুপস্থিতিতে আপনার উত্তরাধিকারীর সঙ্গে প্রয়োজনীয় যোগাযোগ বজায় রাখার জন্য চাইলে তার মোবাইল নম্বর প্রদান করতে পারেন। অনুগ্রহ করে সংখ্যাটি ইংরেজি অঙ্কে লিখুন। নম্বর দিতে না চাইলে “0” লিখুন।</small>
                        <input id="<?php echo esc_attr( $id . '-heir_mobile' ); ?>" name="heir_mobile" type="text" required class="pks-input-short" data-review-label="পেনশনভোগীর উত্তরাধিকারীর মোবাইল নম্বর">
                    </div>
                </div>
            </fieldset>

            <!-- ধাপ ৩: সমিতি সংক্রান্ত তথ্য -->
            <fieldset data-step hidden class="pks-gforms-step">
                <div class="pks-gforms-header-card">
                    <legend class="pks-gforms-banner" tabindex="-1">সমিতি সংক্রান্ত তথ্য / Association Membership Information</legend>
                    <div class="pks-gforms-intro">
                        <p>এই অংশে সদস্যপদ গ্রহণ, সেবামূলক অনুদান এবং সমিতির সঙ্গে সংশ্লিষ্ট প্রয়োজনীয় তথ্য প্রদান করা হবে। অনুগ্রহ করে প্রযোজ্য তথ্যগুলো সঠিকভাবে পূরণ করুন।</p>
                    </div>
                </div>
                <div class="pks-fields pks-fields-single">
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-enrollment_date' ); ?>">
                            <span class="pks-label-bn">সদস্যপদ গ্রহণের তারিখ <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Date of Membership Enrollment</span>
                        </label>
                        <span class="pks-date-sublabel">Date</span>
                        <input id="<?php echo esc_attr( $id . '-enrollment_date' ); ?>" name="enrollment_date" type="date" required class="pks-input-date" data-review-label="সদস্যপদ গ্রহণের তারিখ">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">আপনি কি সমিতির গঠনতন্ত্র, নিয়ম-কানুন ও সিদ্ধান্তসমূহ মেনে চলতে সম্মত ও আগ্রহী? <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Are you willing to abide by the Constitution, Rules, Regulations, and decisions of the Association?</span>
                        </span>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="গঠনতন্ত্রে সম্মতি">
                            <label class="pks-radio-row">
                                <input type="radio" name="agree_constitution" value="হ্যাঁ" required data-review-label="গঠনতন্ত্রে সম্মতি">
                                <span>হ্যাঁ</span>
                            </label>
                            <label class="pks-radio-row">
                                <input type="radio" name="agree_constitution" value="না" data-review-label="গঠনতন্ত্রে সম্মতি">
                                <span>না</span>
                            </label>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">সমিতির গঠনতন্ত্র, নিয়ম-কানুন ও শৃঙ্খলাবিধি লঙ্ঘন অথবা রাষ্ট্রের প্রচলিত আইনবিরোধী কোনো কর্মকাণ্ডে জড়িত হলে সংশ্লিষ্ট সদস্যের সদস্যপদ বাতিল, স্থগিত বা প্রত্যাহারের বিষয়ে সমিতির গঠনতন্ত্র অনুযায়ী গৃহীত সিদ্ধান্ত মেনে নিতে আপনি কি সম্মত? <span class="pks-req">*</span></span>
                        </span>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="শৃঙ্খলাবিধিতে সম্মতি">
                            <label class="pks-radio-row">
                                <input type="radio" name="agree_discipline" value="হ্যাঁ" required data-review-label="শৃঙ্খলাবিধিতে সম্মতি">
                                <span>হ্যাঁ</span>
                            </label>
                            <label class="pks-radio-row">
                                <input type="radio" name="agree_discipline" value="না" data-review-label="শৃঙ্খলাবিধিতে সম্মতি">
                                <span>না</span>
                            </label>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">আপনি কি বার্ষিক এককালীন ১,৫০০/- (এক হাজার পাঁচশত) টাকা সদস্য ফি ও সমিতির পরিচালন ফি হিসেবে প্রদান করে সদস্য হতে আগ্রহী? <span class="pks-req">*</span></span>
                        </span>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="বার্ষিক ফি সম্মতি">
                            <label class="pks-radio-row">
                                <input type="radio" name="agree_fee" value="হ্যাঁ" required data-review-label="১,৫০০/- ফি প্রদানে আগ্রহী">
                                <span>হ্যাঁ</span>
                            </label>
                            <label class="pks-radio-row">
                                <input type="radio" name="agree_fee" value="না" data-review-label="১,৫০০/- ফি প্রদানে আগ্রহী">
                                <span>না</span>
                            </label>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">আপনি কত টাকা পরিশোধ করেছেন? <span class="pks-req">*</span></span>
                            <span class="pks-label-en">How Much Have You Paid?</span>
                        </span>
                        <small class="pks-hint">সদস্য হওয়ার জন্য ৫০০/- (পাঁচশত) টাকা এককালীন সদস্য ভর্তি ফি এবং এক বছরের জন্য ১,০০০/- (এক হাজার) টাকা বার্ষিক ফি প্রদান করতে হবে। সর্বমোট ১,৫০০/- (এক হাজার পাঁচশত) টাকা সমিতির পরিচালন ব্যয় নির্বাহের জন্য প্রদানযোগ্য।</small>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="পরিশোধিত টাকা">
                            <label class="pks-radio-row">
                                <input type="radio" name="paid_amount" value="1500" required data-review-label="পরিশোধিত টাকা">
                                <span>1500</span>
                            </label>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">অর্থ পরিশোধের মাধ্যম / Payment Method <span class="pks-req">*</span></span>
                        </span>
                        <p class="pks-pay-number">📱 bKash / Rocket: +880 1711-469554</p>
                        <small class="pks-hint pks-hint-italic">ব্যাংক থেকে পেমেন্ট করতে চাইলে, উপরের bKash নম্বরে ট্রান্সফার করতে পারবেন। যে মাধ্যমেই পেমেন্ট করা হোক না কেন, প্রযোজ্য ট্রান্সফার/Cash Out চার্জসহ নির্ধারিত অর্থ পরিশোধ করার অনুরোধ করা হচ্ছে।</small>
                        <small class="pks-hint pks-hint-italic">চার্জের উদাহরণ: ১,৫০০/- টাকার জন্য ৩০/- টাকা Cash Out চার্জস</small>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="অর্থ পরিশোধের মাধ্যম">
                            <?php foreach ( $pay_opts as $pidx => $po ) : ?>
                                <label class="pks-radio-row">
                                    <input type="radio" name="payment_method" value="<?php echo esc_attr( $po ); ?>" <?php echo 0 === $pidx ? 'required' : ''; ?> data-review-label="অর্থ পরিশোধের মাধ্যম">
                                    <span><?php echo esc_html( $po ); ?></span>
                                </label>
                            <?php endforeach; ?>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-payment_sender' ); ?>">
                            <span class="pks-label-bn">যে বিকাশ/রকেট নম্বর থেকে অর্থ পাঠিয়েছেন। <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Payment Sender’s bKash/Rocket Number</span>
                        </label>
                        <small class="pks-hint"><strong>নির্দেশনা:</strong> সকল নম্বর ইংরেজি অঙ্কে লিখুন। বিকাশ/রকেটে টাকা পাঠালে প্রেরকের নম্বর এবং ব্যাংকের মাধ্যমে পাঠালে ট্রানজেকশন আইডি (Transaction ID) উল্লেখ করুন। নিবন্ধন নিশ্চিত করতে পেমেন্ট রসিদের স্ক্রিনশট অর্থ সম্পাদকের WhatsApp অ্যাকাউন্টে পাঠান।</small>
                        <input id="<?php echo esc_attr( $id . '-payment_sender' ); ?>" name="payment_sender" type="text" required class="pks-input-short" data-review-label="যে বিকাশ/রকেট নম্বর থেকে অর্থ পাঠিয়েছেন">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <span class="pks-bilingual-label">
                            <span class="pks-label-bn">আপনি কি সমিতির তহবিলে স্বেচ্ছায় অতিরিক্ত অর্থ প্রদান করতে আগ্রহী? <span class="pks-req">*</span></span>
                            <span class="pks-label-en">Are you willing to make an additional voluntary contribution to the Association’s fund?</span>
                        </span>
                        <div class="pks-radio-stack" role="radiogroup" aria-label="স্বেচ্ছা অনুদান">
                            <label class="pks-radio-row">
                                <input type="radio" name="voluntary_donate" value="হ্যাঁ" required data-review-label="তহবিলে স্বেচ্ছা অনুদান">
                                <span>হ্যাঁ</span>
                            </label>
                            <label class="pks-radio-row">
                                <input type="radio" name="voluntary_donate" value="না" data-review-label="তহবিলে স্বেচ্ছা অনুদান">
                                <span>না</span>
                            </label>
                        </div>
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-donation_amount' ); ?>">
                            <span class="pks-label-bn">আপনি সমিতির তহবিলে অতিরিক্ত কত টাকা অর্থ প্রদান করতে আগ্রহী? <span class="pks-req">*</span></span>
                        </label>
                        <small class="pks-hint pks-hint-italic">অনুগ্রহ করে টাকার পরিমাণ অঙ্কে লিখুন এবং এ বিষয়ে সমিতির নির্ধারিত সদস্যদের সঙ্গে যোগাযোগ করুন। অতিরিক্ত অর্থ প্রদান করতে আগ্রহী না হলে অনুগ্রহ করে ইংরেজি অঙ্কে “0” (শূন্য) লিখুন।</small>
                        <input id="<?php echo esc_attr( $id . '-donation_amount' ); ?>" name="donation_amount" type="number" required min="0" class="pks-input-short" data-review-label="অতিরিক্ত অনুদানের পরিমাণ">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-photo' ); ?>">
                            <span class="pks-label-bn">আইডি কার্ডের জন্য আপনার একটি ছবি আপলোড করুন। Please upload a photo for your ID card</span>
                        </label>
                        <small class="pks-hint pks-hint-italic">নির্দেশনা: অনুগ্রহ করে সামনের দিক থেকে তোলা সাম্প্রতিক, পরিষ্কার ও পাসপোর্ট সাইজের ছবি আপলোড করুন।</small>
                        <small class="pks-hint pks-hint-italic">Accepted file formats: JPG, JPEG, PNG, WebP<br>Maximum file size: 10 MB</small>
                        <input id="<?php echo esc_attr( $id . '-photo' ); ?>" name="photo" type="file" accept="image/jpeg,image/png,image/webp" class="pks-input-file">
                    </div>
                    <div class="pks-field pks-gforms-card">
                        <label class="pks-bilingual-label" for="<?php echo esc_attr( $id . '-signature' ); ?>">
                            <span class="pks-label-bn">আইডি কার্ডের জন্য আপনার স্বাক্ষর আপলোড করুন।</span>
                            <span class="pks-label-en">Please upload your signature for your ID card</span>
                        </label>
                        <small class="pks-hint pks-hint-italic">নির্দেশনা: সাদা কাগজের ওপর স্বাক্ষর করে পর্যাপ্ত আলোতে তোলা পরিষ্কার ও স্পষ্ট স্বাক্ষরের ছবি আপলোড করুন।</small>
                        <small class="pks-hint pks-hint-italic">Accepted file formats: JPG, JPEG, PNG, WebP<br>Maximum file size: 10 MB</small>
                        <input id="<?php echo esc_attr( $id . '-signature' ); ?>" name="signature" type="file" accept="image/jpeg,image/png,image/webp" class="pks-input-file">
                    </div>
                </div>

                <div class="pks-gforms-header-card pks-declaration-card">
                    <div class="pks-gforms-banner">তথ্য প্রদানের ঘোষণা</div>
                    <div class="pks-gforms-intro">
                        <p>আমি ঘোষণা করছি যে, এই ফর্মে প্রদত্ত সকল তথ্য ও নথি আমি জেনে-বুঝে, স্বেচ্ছায় এবং সঠিক তথ্যের ভিত্তিতে প্রদান করছি। আমার জ্ঞাতসারে এখানে কোনো ভুয়া, মিথ্যা, ভুল, অসম্পূর্ণ বা বিভ্রান্তিকর তথ্য নেই। আমি সম্মতি দিচ্ছি যে, আমার প্রদত্ত তথ্য ও নথি <strong>৫০% পেনশন সমর্থনকারী কল্যাণ সমিতি, বাংলাদেশ</strong>-এর সদস্য নিবন্ধন, তথ্য সংরক্ষণ, যোগাযোগ, যাচাই এবং বৈধ সাংগঠনিক ও সদস্যস্বার্থসংশ্লিষ্ট কার্যক্রমে প্রয়োজন অনুযায়ী ব্যবহার ও সংরক্ষণ করা যেতে পারে।</p>
                        <p><strong>এই ফর্মে কোনো ভুল, মিথ্যা, ভুয়া বা বিভ্রান্তিকর তথ্য প্রদান করা হলে তার সম্পূর্ণ দায়ভার তথ্য প্রদানকারী সদস্যের।</strong></p>
                        <p style="margin-bottom:0;"><strong>ধন্যবাদ।</strong></p>
                    </div>
                </div>
                <label class="pks-consent">
                    <input type="checkbox" required>
                    <span>উপরোক্ত ঘোষণা ও শর্তাবলীর সাথে আমি সম্পূর্ণরূপে সম্মত।</span>
                </label>
                <p class="pks-error" data-error hidden role="alert"></p>
            </fieldset>

            <div class="pks-actions">
                <button type="button" class="pks-btn-secondary" data-back hidden><?php echo esc_html( $labels['previous'] ); ?></button>
                <button type="button" class="pks-btn-primary" data-next><?php echo esc_html( $labels['continue'] ); ?></button>
                <button type="button" class="pks-btn-primary" data-complete hidden><?php echo esc_html( $labels['submit'] ); ?></button>
            </div>
        </form>

        <div class="pks-finished-card" data-finished tabindex="-1" hidden>
            <div class="pks-finished-badge" aria-hidden="true">✓</div>
            <h3 data-finished-heading><?php echo esc_html( $labels['complete'] ); ?></h3>
            <p><strong>রেফারেন্স কোড:</strong> <code data-ref-code>—</code> · অবস্থা: <strong>অ্যাডমিন অনুমোদনের অপেক্ষায় (Pending)</strong></p>
            <dl class="pks-review" data-final-summary></dl>
            <div class="pks-actions">
                <button type="button" class="pks-btn-primary" data-print>প্রিন্ট সামারি</button>
                <a class="pks-btn-secondary pks-link-btn" href="/members/">সদস্য তালিকা দেখুন</a>
                <button type="button" class="pks-btn-secondary" data-reset>নতুন আরেকটি আবেদন করুন</button>
            </div>
        </div>
    </section>
    <?php
    return ob_get_clean();
}
add_shortcode( 'pks_membership', 'pks_render_membership' );
