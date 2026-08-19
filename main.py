"""
JarvisOS — Neural Interface (Android APK shell)
Renders assets/index.html inside a native Android WebView (immersive fullscreen).
Fallback: opens the HTML in the system browser on desktop.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_FILE = os.path.join(BASE_DIR, "assets", "index.html")
IS_ANDROID = bool(os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_STORAGE")
                  or os.environ.get("ANDROID_UNPACK") or os.environ.get("PYTHON_SERVICE_ARGUMENT"))


def open_webview():
    if IS_ANDROID:
        try:
            from jnius import autoclass
            from android.runnable import run_on_ui_thread

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            WebView = autoclass("android.webkit.WebView")
            WebViewClient = autoclass("android.webkit.WebViewClient")
            WebSettings = autoclass("android.webkit.WebSettings")
            LayoutParams = autoclass("android.view.ViewGroup$LayoutParams")

            activity = PythonActivity.mActivity
            web = WebView(activity)
            web.setWebViewClient(WebViewClient())
            web.setBackgroundColor(0xFF020617)
            s = web.getSettings()
            s.setJavaScriptEnabled(True)
            s.setDomStorageEnabled(True)
            s.setAllowFileAccess(True)
            s.setMediaPlaybackRequiresUserGesture(False)
            s.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW)

            @run_on_ui_thread
            def attach():
                activity.addContentView(web, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))

            attach()
            web.loadUrl("file://" + HTML_FILE)
            return True
        except Exception as e:
            print("[JarvisOS] WebView unavailable:", e)

    if os.path.exists(HTML_FILE):
        import webbrowser
        webbrowser.open("file://" + os.path.normpath(HTML_FILE))
    return False


def run_app():
    try:
        import kivy  # noqa: F401
    except Exception:
        open_webview()
        return

    from kivy.app import App
    from kivy.clock import Clock
    from kivy.core.window import Window
    from kivy.uix.label import Label
    from kivy.uix.floatlayout import FloatLayout

    Window.clearcolor = (0.008, 0.024, 0.091, 1)

    class JarvisShellApp(App):
        title = "JarvisOS"

        def build(self):
            root = FloatLayout()
            root.add_widget(Label(text="J.A.R.V.I.S.", font_size="34sp",
                                  color=(0.0, 0.94, 1.0, 1.0), bold=True,
                                  pos_hint={"center_x": 0.5, "center_y": 0.5}))
            Clock.schedule_once(lambda dt: open_webview(), 0.3)
            return root

        def on_pause(self):
            return True

    JarvisShellApp().run()


if __name__ == "__main__":
    if IS_ANDROID:
        run_app()
    else:
        open_webview()
