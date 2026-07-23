/// Customer Portal target — Flutter Web, mobile-first.
///
/// Traces to: Development Blueprint Section 0, Note 2 (Customer Portal
/// implemented as Flutter Web, within the unified Flutter frontend —
/// approved as a **permanent enterprise standard** at Phase 7 freeze, not
/// a per-milestone choice). Built with `flutter build web` from this same
/// workspace — no separate web stack, per that standard.
///
/// M0 SCOPE: bootstrap only. Module 16's scoped views into Modules 7/8/9
/// arrive in the Roadmap's M7 pass, not here.
library;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/bootstrap_shell.dart';

void main() {
  runApp(const ProviderScope(child: CustomerPortalApp()));
}

class CustomerPortalApp extends StatelessWidget {
  const CustomerPortalApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'MN OneERP — Customer Portal',
      home: const BootstrapShell(targetName: 'Customer Portal'),
    );
  }
}
