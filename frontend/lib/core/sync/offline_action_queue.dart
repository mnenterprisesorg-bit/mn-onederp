/// Offline sync engine — the reusable mechanism.
///
/// Traces to: Development Blueprint Section 11 (Offline Synchronization
/// Strategy — "implements SRS Module 11 and API Design Section 15 as a
/// single, reusable engine rather than logic embedded in the Engineer
/// App's feature code"), Coding Standards Section 14 (module isolation —
/// built once, used by any offline-capable feature without
/// reimplementation).
///
/// This is a SKELETON: the queue data structure, ordering, and the
/// replay-on-reconnect control flow are real and generic. What's NOT
/// implemented here is any specific action *type* (check-in, photo-add,
/// material-log, signature-capture, job-complete — SRS Module 11's five
/// action types) or the actual local persistence backing store (Drift is
/// a dependency, but no table schema is defined yet) — both are Module
/// 11's own feature-level concern, out of scope for framework scaffolding.
library;

enum SyncStatus { queued, syncing, synced, failed, conflict }

/// One queued offline action — generic across whatever action types a
/// later feature defines. `payload` is intentionally untyped JSON here,
/// mirroring Phase 4's own `offline_action_queue.payload JSONB` design
/// (Section 14.1) for the identical reason: it must accommodate action
/// types not yet known to this generic engine.
class QueuedAction {
  QueuedAction({
    required this.id,
    required this.actionType,
    required this.payload,
    required this.sequenceNumber,
    required this.clientTimestamp,
    this.status = SyncStatus.queued,
  });

  final String id;
  final String actionType;
  final Map<String, dynamic> payload;
  final int sequenceNumber;
  final DateTime clientTimestamp;
  SyncStatus status;
}

/// The outcome of attempting to sync one action — mirrors API Design
/// Section 15.5's "per-action outcome, never a single batch-level status."
sealed class SyncOutcome {
  const SyncOutcome();
}

class SyncSuccess extends SyncOutcome {
  const SyncSuccess(this.actionId);
  final String actionId;
}

class SyncFailure extends SyncOutcome {
  const SyncFailure(this.actionId, this.reason);
  final String actionId;
  final String reason;
}

/// A genuine conflict — NOT modeled as a failure (Coding Standards /
/// Blueprint Section 11: "both versions are legitimately preserved").
class SyncConflict extends SyncOutcome {
  const SyncConflict(this.actionId, this.localPayload, this.serverPayload);
  final String actionId;
  final Map<String, dynamic> localPayload;
  final Map<String, dynamic> serverPayload;
}

/// Function signature a feature implements to actually submit one action
/// to the backend — injected, per Coding Standards Section 13, so the
/// engine itself has zero knowledge of any specific API endpoint.
typedef ActionSubmitter = Future<SyncOutcome> Function(QueuedAction action);

/// The reusable engine: holds a local queue, replays it in order on
/// demand, and reports per-action outcomes. A failure on action N never
/// blocks 1..N-1 from having already committed (SRS-LOGIC-ENG-001) —
/// enforced here by processing sequentially and continuing past a single
/// failure, never aborting the whole batch.
class OfflineActionQueueEngine {
  OfflineActionQueueEngine({required this.submitter});

  final ActionSubmitter submitter;
  final List<QueuedAction> _queue = [];

  void enqueue(QueuedAction action) {
    _queue.add(action);
  }

  List<QueuedAction> get pending =>
      List.unmodifiable(_queue.where((a) => a.status == SyncStatus.queued));

  /// Replays every queued action in sequence-number order. Returns one
  /// outcome per action — the caller decides how to surface conflicts
  /// (never auto-resolved either direction, per BR-ENG-002).
  Future<List<SyncOutcome>> replay() async {
    final ordered = List<QueuedAction>.from(_queue)
      ..sort((a, b) => a.sequenceNumber.compareTo(b.sequenceNumber));

    final outcomes = <SyncOutcome>[];
    for (final action in ordered) {
      if (action.status == SyncStatus.synced) continue;
      action.status = SyncStatus.syncing;
      final outcome = await submitter(action);
      switch (outcome) {
        case SyncSuccess():
          action.status = SyncStatus.synced;
        case SyncFailure():
          action.status = SyncStatus.failed;
        case SyncConflict():
          action.status = SyncStatus.conflict;
      }
      outcomes.add(outcome);
    }
    return outcomes;
  }
}
