package com.pokapomnyat.game;

import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
    }

    // WebView не узнаёт, что приложение свёрнуто, поэтому говорим странице сами: музыка в фоне молчит.
    @Override
    public void onPause() {
        super.onPause();
        if (bridge != null) bridge.triggerDocumentJSEvent("pause");
    }

    @Override
    public void onResume() {
        super.onResume();
        if (bridge != null) bridge.triggerDocumentJSEvent("resume");
    }
}
