# Decision log (top five)

## D1 OpenTelemetry Collector instead of Elastic Agent
**Chose:** OTel Collector agents and gateway. **Alternatives:** Elastic Agent with Fleet; Filebeat. **Why:** Elastic's downloads weren't reachable from the lab; the collector does the same jobs and is vendor-neutral. **What would change my mind:** an Elasticsearch deployment: then Elastic Agent integrations save writing parsers.

## D2 Persistent sending queue on every agent
**Chose:** disk-backed queue. **Alternatives:** in-memory queue (default). **Why:** run B lost 206 events when the agent restarted during an outage; run C lost none. **What would change my mind:** hosts without spare disk: then a local buffer on the gateway side instead.

## D3 Filter v2, not v1
**Chose:** narrow filter (37% saved). **Alternatives:** v1 (39%); no filter. **Why:** v1 broke two use cases. **What would change my mind:** the app moving token failures out of DEBUG: then v1's simpler rule is safe.

## D4 Observed time for sources with no timestamp
**Chose:** use collector observed time and tag it. **Alternatives:** drop the records; guess from neighbours. **Why:** the events matter (sshd logins, egress denials) and the tag keeps it honest. **What would change my mind:** nothing in parsing: the fix is in collection (journald/syslog), already planned.

## D5 Retention by use case, holds tested inside the window
**Chose:** 365 / 90 / 30 days with legal holds and snapshot retention. **Alternatives:** one retention for everything. **Why:** cost follows the use cases; backups must obey the same rules. **What would change my mind:** a regulator's minimum period for any stream.
