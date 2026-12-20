"""Deterministic comparisons and reconciled growth attributions."""
from analysis import segment_changes


def margin_bridge(focus, peer):
    """Difference is expressed in percentage points, focus minus peer."""
    gross = focus.gross_margin - peer.gross_margin
    expenses = (focus.gross_margin - focus.operating_margin) - (peer.gross_margin - peer.operating_margin)
    return gross, expenses, gross - expenses


def growth_bridge(history, current, segments, focus):
    """Return signed reporting-basis revenue changes in USD millions."""
    row = current.loc[current.company.eq(focus)]
    if row.empty:
        return []
    now = row.iloc[0]
    prior = history.loc[history.company.eq(focus) & history.fy.eq(now.fy - 1)]
    if prior.empty:
        return []
    before = prior.iloc[0]
    view = segment_changes(segments, row)
    old_segments = segments.loc[segments.company.eq(focus) & segments.fy.eq(now.fy - 1)]
    if view.revenue_prior.isna().any() or set(view.segment) != set(old_segments.segment):
        return []
    deltas = [(item.segment, float(item.revenue - item.revenue_prior)) for item in view.itertuples()]
    deltas.append(("Reconciliation", float(now.segment_bridge - before.segment_bridge)))
    if abs(sum(value for _, value in deltas) - (now.revenue - before.revenue)) > .003:
        raise ValueError("Segment changes do not reconcile to the group revenue movement.")
    return deltas
