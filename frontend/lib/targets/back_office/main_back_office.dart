/// Back Office target — desktop-first, tablet-capable.
///
/// Traces to: UI/UX Design Section 1.15 (mobile responsiveness
/// classification), Development Blueprint Section 4 (this target
/// composes every module except Module 11's Engineer App and Module 16's
/// Customer Portal, per UI/UX's own module-to-context mapping).
///
/// M0 SCOPE: bootstrap only. No module features are composed here yet.
library;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/bootstrap_shell.dart';

void main() {
  runApp(const ProviderScope(child: BackOfficeApp()));
}

class BackOfficeApp extends StatelessWidget {
  const BackOfficeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'MN OneERP — Back Office',
      home: const BootstrapShell(targetName: 'Back Office'),
    );
  }
}
