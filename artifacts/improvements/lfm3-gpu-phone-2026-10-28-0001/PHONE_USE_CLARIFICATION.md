# Owner clarification and bounded confirmation

Owner clarified that the phone was being used DURING the final long Arabic NR14
test. Owner explicitly confirmed that the EARLIER short CPU/GPU comparisons were
untouched. Preserve those distinctions; do not retroactively classify every result
as contended. The long run's latency, slowdown and thermal behavior are CONFOUNDED
by other phone activity. Thermal3 is still a real observation, but the contribution
of inference versus user activity cannot be isolated. Earlier full FR12 runs also
recorded thermal3; their observations remain as recorded.

The owner separately authorized one announced~3minute untouched confirmation after
the current run finishes. First finish and cool. Then a NEW confirmation-0001
ledger allows exactly2same-prompt256-token calls: CPU4 and fullGPU+CPU4. Preserve
original four probes and do not reset their allocation. No long-answer repeat.
Do not start a call if it would extend beyond the approved window. Record this
confirmation independently rather than replacing an inconvenient original result.

After idle cooldown the phone remains moderately warm(status2,skin39.7C). To avoid
turning the requested three-minute check into an unbounded wait, the announced
confirmation explicitly measures an UNTOUCHED WARM phone, separately from the
earlier status1starts. The new wrapper allows existing OS throttling through
status3, with no thermal/governor bypass. Record actual start/end states and do
not call these cold/identical-temperature repeats or attribute differences solely
to the backend. Original runners still default to the stricter status<=1 gate.
