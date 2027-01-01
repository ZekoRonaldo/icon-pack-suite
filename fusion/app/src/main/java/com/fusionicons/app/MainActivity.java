package com.fusionicons.app;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import android.content.Intent;
import android.net.Uri;

public class MainActivity extends Activity {
    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }
    private GradientDrawable bg(int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color); d.setCornerRadius(dp(radius)); return d;
    }
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(Color.rgb(16,21,45));
        getWindow().setNavigationBarColor(Color.rgb(16,21,45));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(18), dp(18), dp(18));
        root.setBackgroundColor(Color.rgb(11,16,34));
        TextView title = new TextView(this);
        title.setText("Fusion Icons");
        title.setTextColor(Color.WHITE); title.setTextSize(28); title.setTypeface(null, Typeface.BOLD);
        root.addView(title);
        TextView sub = new TextView(this);
        sub.setText("A vivid, refined fusion of modern Android icon design");
        sub.setTextColor(0xFFB8C6E8); sub.setTextSize(13);
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-1,-2); sp.topMargin=dp(5); sp.bottomMargin=dp(18);
        root.addView(sub,sp);
        Button apply = new Button(this);
        apply.setText("HOW TO APPLY");
        apply.setTextColor(Color.WHITE); apply.setBackground(bg(0xFF397BFF,dp(18)));
        root.addView(apply,new LinearLayout.LayoutParams(-1,dp(52)));
        TextView note = new TextView(this);
        note.setText("Open your launcher's icon/theme settings and select Fusion Icons. Launcher support varies; this pack exposes standard appfilter mappings.");
        note.setTextColor(0xFFB8C6E8); note.setTextSize(12);
        LinearLayout.LayoutParams np = new LinearLayout.LayoutParams(-1,-2); np.topMargin=dp(10); np.bottomMargin=dp(18);
        root.addView(note,np);
        TextView section = new TextView(this);
        section.setText("YOUR ICON COLLECTION");
        section.setTextColor(Color.WHITE); section.setTextSize(14); section.setTypeface(null,Typeface.BOLD);
        root.addView(section);
        ScrollView scroll = new ScrollView(this);
        GridLayout grid = new GridLayout(this); grid.setColumnCount(3);
        String[] names = ICON_NAMES;
        int[] ids = ICON_IDS;
        for (int i=0;i<names.length;i++) {
            LinearLayout cell = new LinearLayout(this); cell.setOrientation(LinearLayout.VERTICAL); cell.setGravity(Gravity.CENTER);
            cell.setPadding(dp(4),dp(10),dp(4),dp(10));
            ImageView image = new ImageView(this); image.setImageResource(ids[i]);
            LinearLayout.LayoutParams ip = new LinearLayout.LayoutParams(dp(58),dp(58)); cell.addView(image,ip);
            TextView label = new TextView(this); label.setText(names[i]); label.setTextColor(0xFFEAF0FF);
            label.setTextSize(10); label.setGravity(Gravity.CENTER); label.setMaxLines(2);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1,dp(34)); lp.topMargin=dp(5); cell.addView(label,lp);
            GridLayout.LayoutParams gp = new GridLayout.LayoutParams(); gp.width=0; gp.columnSpec=GridLayout.spec(GridLayout.UNDEFINED,1f);
            grid.addView(cell,gp);
        }
        scroll.addView(grid); root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1f));
        apply.setOnClickListener(v -> new android.app.AlertDialog.Builder(this)
            .setTitle("Apply Fusion Icons")
            .setMessage("Open your launcher's settings → Icons / Themes → Icon pack → Fusion Icons. Some launchers may require manual application.")
            .setPositiveButton("OK", null).show());
        setContentView(root);
    }
    private static final String[] ICON_NAMES = new String[] { "camera", "contacts", "dialer", "gallery3d", "messaging", "settings", "vending", "music", "calculator", "calendar", "deskclock", "gm", "youtube", "browser", "docs", "contacts", "mixplorer", "truecaller", "plus", "swiftbackup", "sandbox", "stk", "zeroengine", "files", "safetyhub", "googlequicksearchbox", "dolby", "zerolog", "plus", "mobile", "miui", "shopping", "claude", "detector", "authenticator", "superking", "notely", "katana", "myfawry", "mp3tagger", "authenticator2", "bard", "translate", "android", "android", "app", "audioplayer", "unlock", "assistant", "soundcore", "chatgpt", "samsungirremote", "spark", "ksunext", "scores365", "debug", "termux", "swiftkey", "whatsapp", "go", "tra", "integritycheck", "gp", "api", "firefox", "vivo", "oneui", "in Driver", "auraicons" };
    private static final int[] ICON_IDS = new int[] { R.drawable.ic_com_android_camera, R.drawable.ic_com_android_contacts, R.drawable.ic_com_android_dialer, R.drawable.ic_com_android_gallery3d, R.drawable.ic_com_android_messaging, R.drawable.ic_com_android_settings, R.drawable.ic_com_android_vending, R.drawable.ic_com_google_android_apps_youtube_music, R.drawable.ic_com_google_android_calculator, R.drawable.ic_com_google_android_calendar, R.drawable.ic_com_google_android_deskclock, R.drawable.ic_com_google_android_gm, R.drawable.ic_com_google_android_youtube, R.drawable.ic_com_brave_browser, R.drawable.ic_com_google_android_apps_docs, R.drawable.ic_com_google_android_contacts, R.drawable.ic_com_mixplorer, R.drawable.ic_com_truecaller, R.drawable.ic_idm_internet_download_manager_plus, R.drawable.ic_org_swiftapps_swiftbackup, R.drawable.ic_com_android_axion_sandbox, R.drawable.ic_com_android_stk, R.drawable.ic_com_fakhrads_zeroengine, R.drawable.ic_com_google_android_apps_nbu_files, R.drawable.ic_com_google_android_apps_safetyhub, R.drawable.ic_com_google_android_googlequicksearchbox, R.drawable.ic_org_lunaris_dolby, R.drawable.ic_org_zeroone_zerolog, R.drawable.ic_bin_mt_plus, R.drawable.ic_co_instinct_mobile, R.drawable.ic_com_akbon_miui, R.drawable.ic_com_amazon_mshop_android_shopping, R.drawable.ic_com_anthropic_claude, R.drawable.ic_com_arundharamods_detector, R.drawable.ic_com_azure_authenticator, R.drawable.ic_com_camelgames_superking, R.drawable.ic_com_example_notely, R.drawable.ic_com_facebook_katana, R.drawable.ic_com_fawry_myfawry, R.drawable.ic_com_fillobotto_mp3tagger, R.drawable.ic_com_google_android_apps_authenticator2, R.drawable.ic_com_google_android_apps_bard, R.drawable.ic_com_google_android_apps_translate, R.drawable.ic_com_ime_android, R.drawable.ic_com_instagram_android, R.drawable.ic_com_karaokesync_app, R.drawable.ic_com_maxmpz_audioplayer, R.drawable.ic_com_maxmpz_audioplayer_unlock, R.drawable.ic_com_mobiways_assistant, R.drawable.ic_com_oceanwing_soundcore, R.drawable.ic_com_openai_chatgpt, R.drawable.ic_com_personal_samsungirremote, R.drawable.ic_com_readdle_spark, R.drawable.ic_com_rifsxd_ksunext, R.drawable.ic_com_scores365, R.drawable.ic_com_seven_play7_debug, R.drawable.ic_com_termux, R.drawable.ic_com_touchtype_swiftkey, R.drawable.ic_com_whatsapp, R.drawable.ic_com_zhiliaoapp_musically_go, R.drawable.ic_eg_gov_tra, R.drawable.ic_gr_nikolasspyr_integritycheck, R.drawable.ic_mark_via_gp, R.drawable.ic_moe_shizuku_privileged_api, R.drawable.ic_org_mozilla_firefox, R.drawable.ic_rk_android_app_themedicons_vivo, R.drawable.ic_ru_pt_iconpack_oneui, R.drawable.ic_sinet_startup_indriver, R.drawable.ic_studio14_application_auraicons };
}