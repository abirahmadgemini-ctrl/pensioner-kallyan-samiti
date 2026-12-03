<?php
defined( 'ABSPATH' ) || exit;

function pks_membership_text() {
    $default = array(
        'eyebrow'    => 'ONLINE MEMBERSHIP APPLICATION',
        'heading'    => 'Become a member of Pensioners Welfare Association',
        'demo'       => 'Submit your application for committee review. Once approved in the WordPress backend, your public member profile appears automatically in the Member Profiles directory. Mobile number & email stay private for verification.',
        'contact'    => '1. Personal & Contact Details',
        'name_en'    => 'Full name (English)',
        'name_bn'    => 'Full name in Bengali (বাংলা নাম - ঐচ্ছিক)',
        'mobile'     => 'Mobile number (Bangladesh)',
        'email'      => 'Email address (optional)',
        'district'   => 'District of residence',
        'photo'      => 'Profile photo (optional, JPG/PNG up to 2 MB)',
        'pension'    => '2. Pension & Public Profile Details',
        'applicant'  => 'Pensioner / applicant category',
        'applicants' => "Retired government / autonomous employee\nFamily pension recipient (spouse / heir)\nRetired corporate / private sector pensioner\nProspective retiree / guidance seeker",
        'employer'   => 'Former ministry, department, or organisation',
        'year'       => 'Year of retirement (optional)',
        'category'   => 'Membership tier',
        'categories' => "General Member (সাধারণ সদস্য)\nLife Member (আজীবন সদস্য)\nRequest Guidance First (পরামর্শ চাই)",
        'bio'        => 'Brief public introduction (optional)',
        'choice'     => 'Select an option...',
        'review'     => '3. Review & Submit',
        'consent'    => 'I confirm these details are accurate and consent to displaying my public profile (name, district, former department, tier, and photo) in the Member Directory upon admin approval. My phone and email remain private.',
        'previous'   => '← Back',
        'continue'   => 'Continue →',
        'submit'     => 'Submit Membership Application',
        'complete'   => 'Application received! Your membership request is now pending admin review.',
    );
    return array_merge( $default, (array) get_option( 'pks_membership_text', array() ) );
}

add_action( 'admin_init', function () {
    register_setting( 'pks_membership', 'pks_membership_text', array(
        'type'              => 'array',
        'sanitize_callback' => function ( $values ) {
            $saved = array();
            foreach ( array_keys( pks_membership_text() ) as $key ) {
                if ( isset( $values[ $key ] ) && is_string( $values[ $key ] ) && trim( $values[ $key ] ) !== '' ) {
                    $saved[ $key ] = sanitize_textarea_field( $values[ $key ] );
                }
            }
            return $saved;
        },
    ) );
} );

add_action( 'admin_menu', function () {
    add_submenu_page(
        'options-general.php',
        'Membership form (সদস্য ফরম)',
        'Membership form',
        'manage_options',
        'pks-membership',
        function () {
            ?>
            <div class="wrap">
                <h1>Membership form settings (সদস্যপদ ফরমের লেখা ও অপশন)</h1>
                <p>Edit field labels, choices, step titles and submission messages shown on the Membership page. Put each choice on its own line.</p>
                <form method="post" action="options.php">
                    <?php settings_fields( 'pks_membership' ); ?>
                    <table class="form-table"><tbody>
                    <?php foreach ( pks_membership_text() as $key => $text ) : ?>
                        <tr>
                            <th scope="row"><label for="pks-<?php echo esc_attr( $key ); ?>"><?php echo esc_html( ucfirst( str_replace( '_', ' ', $key ) ) ); ?></label></th>
                            <td><textarea class="large-text" rows="<?php echo in_array( $key, array( 'applicants', 'categories', 'demo', 'complete', 'consent' ), true ) ? '3' : '1'; ?>" id="pks-<?php echo esc_attr( $key ); ?>" name="pks_membership_text[<?php echo esc_attr( $key ); ?>]"><?php echo esc_textarea( $text ); ?></textarea></td>
                        </tr>
                    <?php endforeach; ?>
                    </tbody></table>
                    <?php submit_button(); ?>
                </form>
            </div>
            <?php
        }
    );

    add_submenu_page(
        'edit.php?post_type=pks_profile',
        'Membership Requests (সদস্য আবেদন যাচাই)',
        'Pending Requests',
        'edit_posts',
        'pks-membership-requests',
        'pks_render_admin_requests_page'
    );
} );

function pks_build_public_profile_blocks( $info ) {
    $rows = array();
    if ( ! empty( $info['name_bn'] ) ) {
        $rows[] = '<li><strong>Bengali Name:</strong> ' . esc_html( $info['name_bn'] ) . '</li>';
    }
    if ( ! empty( $info['tier'] ) ) {
        $rows[] = '<li><strong>Membership Tier:</strong> ' . esc_html( $info['tier'] ) . '</li>';
    }
    if ( ! empty( $info['applicant'] ) ) {
        $rows[] = '<li><strong>Category:</strong> ' . esc_html( $info['applicant'] ) . '</li>';
    }
    if ( ! empty( $info['district'] ) ) {
        $rows[] = '<li><strong>District:</strong> ' . esc_html( $info['district'] ) . '</li>';
    }
    if ( ! empty( $info['employer'] ) ) {
        $rows[] = '<li><strong>Former Department / Organisation:</strong> ' . esc_html( $info['employer'] ) . '</li>';
    }
    if ( ! empty( $info['year'] ) ) {
        $rows[] = '<li><strong>Retirement Year:</strong> ' . esc_html( $info['year'] ) . '</li>';
    }

    $bio_text = ! empty( $info['bio'] )
        ? $info['bio']
        : sprintf(
            '%s from %s district (%s).',
            ! empty( $info['name_en'] ) ? $info['name_en'] : 'Member',
            ! empty( $info['district'] ) ? $info['district'] : 'Bangladesh',
            ! empty( $info['tier'] ) ? $info['tier'] : 'Member'
        );

    $html  = "<!-- wp:paragraph {\"className\":\"eyebrow\"} -->\n<p class=\"eyebrow\">APPROVED MEMBER PROFILE</p>\n<!-- /wp:paragraph -->\n";
    $html .= "<!-- wp:paragraph -->\n<p>" . esc_html( $bio_text ) . "</p>\n<!-- /wp:paragraph -->\n";
    $html .= "<!-- wp:heading -->\n<h2 class=\"wp-block-heading\">Member Directory Details</h2>\n<!-- /wp:heading -->\n";
    $html .= "<!-- wp:list -->\n<ul class=\"wp-block-list\">" . implode( '', $rows ) . "</ul>\n<!-- /wp:list -->\n";
    $html .= "<!-- wp:buttons -->\n<div class=\"wp-block-buttons\"><!-- wp:button -->\n<div class=\"wp-block-button\"><a class=\"wp-block-button__link wp-element-button\" href=\"/members/\">Back to Member Profiles</a></div>\n<!-- /wp:button --></div>\n<!-- /wp:buttons -->";
    return $html;
}

function pks_render_admin_requests_page() {
    if ( ! current_user_can( 'edit_posts' ) ) {
        return;
    }

    $notice = '';
    if ( isset( $_POST['pks_action'], $_POST['profile_id'] ) ) {
        $profile_id = absint( $_POST['profile_id'] );
        check_admin_referer( 'pks_review_' . $profile_id );
        $post = get_post( $profile_id );
        if ( $post && 'pks_profile' === $post->post_type ) {
            if ( 'approve' === $_POST['pks_action'] ) {
                wp_update_post( array(
                    'ID'          => $profile_id,
                    'post_status' => 'publish',
                ) );
                wp_set_object_terms( $profile_id, array( 'member' ), 'pks_member_group', false );
                $notice = 'Approved & published "' . esc_html( $post->post_title ) . '" to the public Member Profiles directory.';
            } elseif ( 'trash' === $_POST['pks_action'] ) {
                wp_trash_post( $profile_id );
                $notice = 'Moved application "' . esc_html( $post->post_title ) . '" to Trash.';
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
        'posts_per_page' => 20,
        'orderby'        => 'date',
        'order'          => 'DESC',
        'tax_query'      => array(
            array(
                'taxonomy' => 'pks_member_group',
                'field'    => 'slug',
                'terms'    => 'member',
            ),
        ),
    ) );
    ?>
    <div class="wrap">
        <h1>Membership Requests &amp; Profile Approval (সদস্য আবেদন যাচাই ও অনুমোদন)</h1>
        <p>Applications submitted from the frontend Membership Form appear below as <strong>Pending</strong>. Clicking <strong>Approve &amp; Publish</strong> automatically adds the member to the public <a href="<?php echo esc_url( home_url( '/members/' ) ); ?>" target="_blank">Member Profiles</a> page (without exposing private phone/email).</p>

        <?php if ( $notice ) : ?>
            <div class="notice notice-success is-dismissible"><p><?php echo $notice; ?></p></div>
        <?php endif; ?>

        <h2>Pending Review (<?php echo count( $pending ); ?>)</h2>
        <?php if ( empty( $pending ) ) : ?>
            <p>No pending membership applications right now.</p>
        <?php else : ?>
            <table class="widefat fixed striped">
                <thead>
                    <tr>
                        <th style="width:64px">Photo</th>
                        <th>Applicant</th>
                        <th>Private Verification (Admin Only)</th>
                        <th>District &amp; Former Service</th>
                        <th>Tier &amp; Date</th>
                        <th style="width:230px">Action</th>
                    </tr>
                </thead>
                <tbody>
                <?php foreach ( $pending as $item ) :
                    $pid      = $item->ID;
                    $name_bn  = get_post_meta( $pid, '_pks_member_name_bn', true );
                    $mobile   = get_post_meta( $pid, '_pks_member_mobile', true );
                    $email    = get_post_meta( $pid, '_pks_member_email', true );
                    $district = get_post_meta( $pid, '_pks_member_district', true );
                    $employer = get_post_meta( $pid, '_pks_member_employer', true );
                    $year     = get_post_meta( $pid, '_pks_member_year', true );
                    $tier     = get_post_meta( $pid, '_pks_member_tier', true );
                    $ref      = get_post_meta( $pid, '_pks_member_ref', true );
                    $thumb    = get_the_post_thumbnail( $pid, array( 52, 52 ) );
                ?>
                    <tr>
                        <td><?php echo $thumb ? $thumb : '—'; ?></td>
                        <td>
                            <strong><?php echo esc_html( $item->post_title ); ?></strong>
                            <?php if ( $name_bn ) : ?><br><span><?php echo esc_html( $name_bn ); ?></span><?php endif; ?>
                            <?php if ( $ref ) : ?><br><code><?php echo esc_html( $ref ); ?></code><?php endif; ?>
                        </td>
                        <td>
                            <strong>Tel:</strong> <?php echo esc_html( $mobile ?: '—' ); ?><br>
                            <strong>Email:</strong> <?php echo esc_html( $email ?: '—' ); ?>
                        </td>
                        <td>
                            <strong><?php echo esc_html( $district ?: '—' ); ?></strong><br>
                            <?php echo esc_html( $employer ?: 'Not specified' ); ?><?php echo $year ? ' (' . esc_html( $year ) . ')' : ''; ?>
                        </td>
                        <td>
                            <?php echo esc_html( $tier ?: 'Member' ); ?><br>
                            <small><?php echo esc_html( get_the_date( 'Y-m-d H:i', $pid ) ); ?></small>
                        </td>
                        <td>
                            <form method="post" style="display:inline-block;margin-right:6px;">
                                <?php wp_nonce_field( 'pks_review_' . $pid ); ?>
                                <input type="hidden" name="profile_id" value="<?php echo (int) $pid; ?>">
                                <input type="hidden" name="pks_action" value="approve">
                                <?php submit_button( 'Approve & Publish', 'primary small', 'submit', false ); ?>
                            </form>
                            <a class="button button-small" href="<?php echo esc_url( get_edit_post_link( $pid ) ); ?>">Edit</a>
                            <form method="post" style="display:inline-block;margin-left:4px;">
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

        <h2 style="margin-top:2rem;">Recently Published Member Profiles (<?php echo count( $published ); ?>)</h2>
        <?php if ( $published ) : ?>
            <table class="widefat fixed striped">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>District</th>
                        <th>Former Service</th>
                        <th>Tier</th>
                        <th>Public Profile</th>
                    </tr>
                </thead>
                <tbody>
                <?php foreach ( $published as $pub ) : ?>
                    <tr>
                        <td><strong><?php echo esc_html( $pub->post_title ); ?></strong></td>
                        <td><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_district', true ) ?: '—' ); ?></td>
                        <td><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_employer', true ) ?: '—' ); ?></td>
                        <td><?php echo esc_html( get_post_meta( $pub->ID, '_pks_member_tier', true ) ?: 'Member' ); ?></td>
                        <td><a href="<?php echo esc_url( get_permalink( $pub->ID ) ); ?>" target="_blank">View Profile</a> · <a href="<?php echo esc_url( get_edit_post_link( $pub->ID ) ); ?>">Edit</a></td>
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
        wp_send_json_error( array( 'message' => 'Security check failed. Please reload the page and try again.' ), 403 );
    }

    $name_en   = isset( $_POST['name_en'] ) ? sanitize_text_field( wp_unslash( $_POST['name_en'] ) ) : '';
    $name_bn   = isset( $_POST['name_bn'] ) ? sanitize_text_field( wp_unslash( $_POST['name_bn'] ) ) : '';
    $mobile    = isset( $_POST['mobile'] ) ? sanitize_text_field( wp_unslash( $_POST['mobile'] ) ) : '';
    $email     = isset( $_POST['email'] ) ? sanitize_email( wp_unslash( $_POST['email'] ) ) : '';
    $district  = isset( $_POST['district'] ) ? sanitize_text_field( wp_unslash( $_POST['district'] ) ) : '';
    $applicant = isset( $_POST['applicant'] ) ? sanitize_text_field( wp_unslash( $_POST['applicant'] ) ) : '';
    $tier      = isset( $_POST['category'] ) ? sanitize_text_field( wp_unslash( $_POST['category'] ) ) : '';
    $employer  = isset( $_POST['employer'] ) ? sanitize_text_field( wp_unslash( $_POST['employer'] ) ) : '';
    $year      = isset( $_POST['year'] ) ? sanitize_text_field( wp_unslash( $_POST['year'] ) ) : '';
    $bio       = isset( $_POST['bio'] ) ? sanitize_textarea_field( wp_unslash( $_POST['bio'] ) ) : '';

    if ( '' === $name_en || '' === $mobile || '' === $district || '' === $applicant || '' === $tier ) {
        wp_send_json_error( array( 'message' => 'Please complete all required fields before submitting.' ), 400 );
    }

    $summary = sprintf(
        '%s · %s%s',
        $tier,
        $district,
        $employer ? ' · ' . $employer : ''
    );

    $ref_code = 'PKS-' . gmdate( 'ymd' ) . '-' . wp_rand( 1000, 9999 );
    $content  = pks_build_public_profile_blocks( array(
        'name_en'   => $name_en,
        'name_bn'   => $name_bn,
        'district'  => $district,
        'applicant' => $applicant,
        'tier'      => $tier,
        'employer'  => $employer,
        'year'      => $year,
        'bio'       => $bio,
    ) );

    $profile_id = wp_insert_post( wp_slash( array(
        'post_type'    => 'pks_profile',
        'post_status'  => 'pending',
        'post_title'   => $name_en,
        'post_excerpt' => $summary,
        'post_content' => $content,
        'meta_input'   => array(
            '_pks_member_ref'      => $ref_code,
            '_pks_member_name_bn'  => $name_bn,
            '_pks_member_mobile'   => $mobile,
            '_pks_member_email'    => $email,
            '_pks_member_district' => $district,
            '_pks_member_employer' => $employer,
            '_pks_member_year'     => $year,
            '_pks_member_tier'     => $tier,
        ),
    ) ), true );

    if ( is_wp_error( $profile_id ) ) {
        wp_send_json_error( array( 'message' => $profile_id->get_error_message() ), 500 );
    }

    wp_set_object_terms( $profile_id, array( 'member' ), 'pks_member_group', false );

    if ( ! empty( $_FILES['photo']['name'] ) && empty( $_FILES['photo']['error'] ) ) {
        $max_bytes = 2 * 1024 * 1024;
        if ( (int) $_FILES['photo']['size'] <= $max_bytes ) {
            $check = wp_check_filetype_and_ext( $_FILES['photo']['tmp_name'], $_FILES['photo']['name'], array(
                'jpg|jpeg|jpe' => 'image/jpeg',
                'png'          => 'image/png',
                'webp'         => 'image/webp',
            ) );
            if ( ! empty( $check['ext'] ) && ! empty( $check['type'] ) ) {
                require_once ABSPATH . 'wp-admin/includes/file.php';
                require_once ABSPATH . 'wp-admin/includes/media.php';
                require_once ABSPATH . 'wp-admin/includes/image.php';
                $att_id = media_handle_upload( 'photo', $profile_id );
                if ( ! is_wp_error( $att_id ) ) {
                    set_post_thumbnail( $profile_id, $att_id );
                }
            }
        }
    }

    $labels = pks_membership_text();
    wp_send_json_success( array(
        'reference' => $ref_code,
        'message'   => $labels['complete'],
    ) );
}
add_action( 'wp_ajax_pks_submit_membership', 'pks_handle_membership_submission' );
add_action( 'wp_ajax_nopriv_pks_submit_membership', 'pks_handle_membership_submission' );

function pks_membership_input( $id, $key, $labels, $attributes, $hint = '', $required = false ) {
    $field_id = $id . '-' . $key;
    $req_mark = $required ? ' <span class="pks-req" aria-hidden="true">*</span>' : '';
    printf(
        '<div class="pks-field"><label for="%s">%s%s</label><input id="%s" name="%s" data-review-label="%s" %s>%s</div>',
        esc_attr( $field_id ),
        esc_html( $labels[ $key ] ),
        $req_mark,
        esc_attr( $field_id ),
        esc_attr( $key ),
        esc_attr( $labels[ $key ] ),
        $attributes,
        $hint ? '<small class="pks-hint">' . esc_html( $hint ) . '</small>' : ''
    );
}

function pks_membership_select( $id, $key, $labels, $choices, $required = true ) {
    $field_id = $id . '-' . $key;
    $req_mark = $required ? ' <span class="pks-req" aria-hidden="true">*</span>' : '';
    ?>
    <div class="pks-field">
        <label for="<?php echo esc_attr( $field_id ); ?>"><?php echo esc_html( $labels[ $key ] ); ?><?php echo $req_mark; ?></label>
        <select <?php echo $required ? 'required' : ''; ?> id="<?php echo esc_attr( $field_id ); ?>" name="<?php echo esc_attr( $key ); ?>" data-review-label="<?php echo esc_attr( $labels[ $key ] ); ?>">
            <option value=""><?php echo esc_html( $labels['choice'] ); ?></option>
            <?php foreach ( $choices as $choice ) : ?>
                <option value="<?php echo esc_attr( $choice ); ?>"><?php echo esc_html( $choice ); ?></option>
            <?php endforeach; ?>
        </select>
    </div>
    <?php
}

function pks_render_membership() {
    wp_enqueue_script( 'pks-membership', plugins_url( 'membership.js', __FILE__ ), array(), '2.1.0', true );
    wp_enqueue_style( 'pks-membership', plugins_url( 'membership.css', __FILE__ ), array(), '2.1.0' );
    $id        = wp_unique_id( 'pks-membership-' );
    $labels    = pks_membership_text();
    $districts = explode( '|', 'Bagerhat|Bandarban|Barguna|Barishal|Bhola|Bogura|Brahmanbaria|Chandpur|Chapainawabganj|Chattogram|Chuadanga|Cox’s Bazar|Cumilla|Dhaka|Dinajpur|Faridpur|Feni|Gaibandha|Gazipur|Gopalganj|Habiganj|Jamalpur|Jashore|Jhalokati|Jhenaidah|Joypurhat|Khagrachhari|Khulna|Kishoreganj|Kurigram|Kushtia|Lakshmipur|Lalmonirhat|Madaripur|Magura|Manikganj|Meherpur|Moulvibazar|Munshiganj|Mymensingh|Naogaon|Narail|Narayanganj|Narsingdi|Natore|Netrokona|Nilphamari|Noakhali|Pabna|Panchagarh|Patuakhali|Pirojpur|Rajbari|Rajshahi|Rangamati|Rangpur|Satkhira|Shariatpur|Sherpur|Sirajganj|Sunamganj|Sylhet|Tangail|Thakurgaon|Outside Bangladesh' );
    ob_start();
    ?>
    <section class="pks-membership" aria-labelledby="<?php echo esc_attr( $id ); ?>" data-pks-membership data-ajax-url="<?php echo esc_url( admin_url( 'admin-ajax.php' ) ); ?>" data-nonce="<?php echo esc_attr( wp_create_nonce( 'pks_membership_submit' ) ); ?>">
        <div class="pks-membership-head">
            <span class="eyebrow"><?php echo esc_html( $labels['eyebrow'] ); ?></span>
            <h2 id="<?php echo esc_attr( $id ); ?>"><?php echo esc_html( $labels['heading'] ); ?></h2>
            <p class="pks-demo-message"><?php echo esc_html( $labels['demo'] ); ?></p>
        </div>

        <noscript><p>Please enable JavaScript to submit the three-step membership application.</p></noscript>

        <form data-flow hidden enctype="multipart/form-data" novalidate>
            <ol class="pks-steps" aria-label="Application steps">
                <?php foreach ( array( 'contact', 'pension', 'review' ) as $step => $key ) : ?>
                    <li data-step-indicator <?php echo 0 === $step ? 'aria-current="step"' : ''; ?>>
                        <span class="pks-step-num" aria-hidden="true"><?php echo (int) ( $step + 1 ); ?></span>
                        <span class="pks-step-label"><?php echo esc_html( $labels[ $key ] ); ?></span>
                    </li>
                <?php endforeach; ?>
            </ol>

            <fieldset data-step>
                <legend tabindex="-1"><?php echo esc_html( $labels['contact'] ); ?></legend>
                <div class="pks-fields">
                    <?php
                    pks_membership_input( $id, 'name_en', $labels, 'autocomplete="off" required maxlength="100" placeholder="e.g. Md. Rafiqul Islam"', '', true );
                    pks_membership_input( $id, 'name_bn', $labels, 'autocomplete="off" maxlength="100" placeholder="যেমন: মোঃ রফিকুল ইসলাম"', '', false );
                    pks_membership_input( $id, 'mobile', $labels, 'type="tel" inputmode="tel" autocomplete="off" required pattern="(?:(?:\+?880)|0)1[3-9][0-9]{8}" placeholder="017XXXXXXXX"', 'Accepts 01XXXXXXXXX, +8801XXXXXXXXX, or Bengali digits (kept private).', true );
                    pks_membership_input( $id, 'email', $labels, 'type="email" autocomplete="off" maxlength="150" placeholder="name@example.com"', 'Kept private for admin communication.', false );
                    pks_membership_select( $id, 'district', $labels, $districts, true );
                    ?>
                    <div class="pks-field">
                        <label for="<?php echo esc_attr( $id . '-photo' ); ?>"><?php echo esc_html( $labels['photo'] ); ?></label>
                        <input id="<?php echo esc_attr( $id . '-photo' ); ?>" name="photo" type="file" accept="image/jpeg,image/png,image/webp">
                        <small class="pks-hint">Shown on your public profile card after admin approval.</small>
                    </div>
                </div>
            </fieldset>

            <fieldset data-step hidden>
                <legend tabindex="-1"><?php echo esc_html( $labels['pension'] ); ?></legend>
                <div class="pks-fields">
                    <?php
                    pks_membership_select( $id, 'applicant', $labels, preg_split( '/\R/', $labels['applicants'], -1, PREG_SPLIT_NO_EMPTY ), true );
                    pks_membership_select( $id, 'category', $labels, preg_split( '/\R/', $labels['categories'], -1, PREG_SPLIT_NO_EMPTY ), true );
                    pks_membership_input( $id, 'employer', $labels, 'maxlength="120" placeholder="e.g. Ministry of Finance / Bangladesh Railway"', '', false );
                    pks_membership_input( $id, 'year', $labels, 'type="number" inputmode="numeric" min="1950" max="' . esc_attr( gmdate( 'Y' ) ) . '" placeholder="e.g. 2019"', '', false );
                    ?>
                    <div class="pks-field pks-field-full">
                        <label for="<?php echo esc_attr( $id . '-bio' ); ?>"><?php echo esc_html( $labels['bio'] ); ?></label>
                        <textarea id="<?php echo esc_attr( $id . '-bio' ); ?>" name="bio" rows="3" maxlength="400" placeholder="Short note about your career or how you would like to participate..." data-review-label="<?php echo esc_attr( $labels['bio'] ); ?>"></textarea>
                    </div>
                </div>
            </fieldset>

            <fieldset data-step hidden>
                <legend tabindex="-1"><?php echo esc_html( $labels['review'] ); ?></legend>
                <div class="pks-review-box">
                    <dl class="pks-review" data-review></dl>
                </div>
                <label class="pks-consent">
                    <input type="checkbox" required>
                    <span><?php echo esc_html( $labels['consent'] ); ?></span>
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
            <p><strong>Reference ID:</strong> <code data-ref-code>—</code> · Status: <strong>Pending Backend Approval</strong></p>
            <dl class="pks-review" data-final-summary></dl>
            <div class="pks-actions">
                <button type="button" class="pks-btn-primary" data-print>Print summary</button>
                <a class="pks-btn-secondary pks-link-btn" href="/members/">View Member Profiles</a>
                <button type="button" class="pks-btn-secondary" data-reset>Submit another entry</button>
            </div>
        </div>
    </section>
    <?php
    return ob_get_clean();
}
add_shortcode( 'pks_membership', 'pks_render_membership' );
