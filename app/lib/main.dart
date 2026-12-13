import 'package:flutter/material.dart';
import 'package:flutter_inappwebview/flutter_inappwebview.dart';
import 'package:permission_handler/permission_handler.dart';

void main() => runApp(const BestWifiApp());

class BestWifiApp extends StatelessWidget {
  const BestWifiApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Best Wi-Fi KIIT',
        theme: ThemeData(colorSchemeSeed: const Color(0xff176e57), useMaterial3: true),
        home: const FinderPage(),
      );
}

class FinderPage extends StatefulWidget {
  const FinderPage({super.key});
  @override
  State<FinderPage> createState() => _FinderPageState();
}

class _FinderPageState extends State<FinderPage> {
  InAppWebViewController? controller;
  double progress = 0;

  @override
  Widget build(BuildContext context) => Scaffold(
        body: SafeArea(
          child: Column(children: [
            if (progress < 1) LinearProgressIndicator(value: progress == 0 ? null : progress),
            Expanded(
              child: InAppWebView(
                initialFile: 'assets/best-wifi-kiit.html',
                initialSettings: InAppWebViewSettings(
                  javaScriptEnabled: true,
                  geolocationEnabled: true,
                  useShouldOverrideUrlLoading: true,
                  allowsBackForwardNavigationGestures: true,
                  supportZoom: true,
                ),
                onWebViewCreated: (web) => controller = web,
                onGeolocationPermissionsShowPrompt: (web, origin) async {
                  final permission = await Permission.locationWhenInUse.request();
                  return GeolocationPermissionShowPromptResponse(
                    origin: origin,
                    allow: permission.isGranted,
                    retain: false,
                  );
                },
                onProgressChanged: (_, value) => setState(() => progress = value / 100),
              ),
            ),
          ]),
        ),
      );
}
