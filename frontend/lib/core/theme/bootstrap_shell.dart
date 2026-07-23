/// Minimal bootstrap shell.
///
/// Traces to: Milestone M0 scope boundary — "Do NOT implement UI screens
/// beyond application bootstrap." This is deliberately not a designed
/// screen: no visual design tokens, no typography system, no layout
/// beyond confirming the target launched. Real screens arrive per module,
/// following the frozen UI/UX Design document's per-module specifications
/// (Screen Inventory, Layout Structure, etc.) — this widget is not one of
/// those, and should be replaced, not extended, once the first real
/// screen lands.
library;

import 'package:flutter/material.dart';

class BootstrapShell extends StatelessWidget {
  const BootstrapShell({super.key, required this.targetName});

  final String targetName;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text('MN OneERP', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 8),
            Text('$targetName — application bootstrap (Milestone M0)'),
          ],
        ),
      ),
    );
  }
}
