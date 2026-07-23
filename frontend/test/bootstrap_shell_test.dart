/// Framework bootstrap smoke test.
///
/// Traces to: Milestone M0 (Master Implementation Roadmap Section 1).
/// Verifies the scaffolding itself renders — not any business rule
/// (there are none yet).
library;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_onederp_frontend/core/theme/bootstrap_shell.dart';

void main() {
  testWidgets('BootstrapShell renders target name', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(home: BootstrapShell(targetName: 'Test Target')),
    );

    expect(find.text('MN OneERP'), findsOneWidget);
    expect(find.textContaining('Test Target'), findsOneWidget);
  });
}
