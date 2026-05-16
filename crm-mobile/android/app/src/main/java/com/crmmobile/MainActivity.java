package com.crmmobile;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;
import android.graphics.Color;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        
        TextView textView = new TextView(this);
        textView.setText("CRM 移动端应用\n版本: 1.0.0\n\n构建成功！");
        textView.setTextSize(20);
        textView.setTextColor(Color.parseColor("#409eff"));
        textView.setGravity(android.view.Gravity.CENTER);
        setContentView(textView);
    }
}
