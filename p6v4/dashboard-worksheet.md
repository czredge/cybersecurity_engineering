# P6-V4 worksheet: analyst and management views

## 1. Audiences
For each view: who reads it, how often, and what they do next because of it. A panel nobody acts on comes out.

## 2. One definition per metric (`metrics.py`)
Name, query, time window, time zone, and what's excluded (future timestamps, partial periods, test or generated data).

## 3. Build (`build_views.py`)
- Every page: built time, data source, and any caveat at the top.
- Status: colour + symbol + word.
- One axis per chart; complete periods only (or the partial one clearly marked); empty intervals as zero or gaps, never joined.
- Retained data is not traffic: don't chart a stream over a window longer than its retention.

## 4. Check (`check_views.py`)
Recompute every number with an independent query; compare numbers that appear on both views.

## 5. Look
Open each chart as its reader. Write down what it could wrongly suggest ("attacks fell", "web traffic quadrupled", "data is stale"). Fix, rebuild, keep both versions.
