/// Engineer App target — mobile-first, exclusively (UI/UX Design Section
/// 14.14: "no desktop-equivalent design; designed for a phone or small
/// tablet held/used one-handed in field conditions").
///
/// M0 SCOPE: bootstrap only. Module 11's Job Execution flow and the
/// offline sync engine's UI wiring (lib/core/sync/) arrive in the
/// Roadmap's M5 pass, not here.
library;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/bootstrap_shell.dart';

void main() {
  runApp(const ProviderScope(child: EngineerApp()));
}

class EngineerApp extends StatelessWidget {
  const EngineerApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'MN OneERP — Engineer',
      home: const BootstrapShell(targetName: 'Engineer App'),
    );
  }
}
