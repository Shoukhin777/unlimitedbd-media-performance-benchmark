# UnlimitedBD Media Performance Benchmark

Created and owned by Shoukhin.

Compare repeated like-for-like media job timings, compute median and tail latency and reject benchmark comparisons with unequal workload evidence.

## Quick start

Python 3.10+; no third-party Python packages.

~~~sh
python tool.py example.json
python tool.py --media LOCAL_FILE
python -m unittest -v
~~~

See [example.json](example.json) for the synthetic input schema and configurable thresholds. Exit code 0 means the input was processed, not that a release has been approved. Exit code 2 means invalid input or analysis unavailable.

## Scope and limitations

Local decode microbenchmark with warm-up plus three timed trials and identical output digest. Does not benchmark actual Blender/Resolve projects, GPU throughput or infer visual quality from a hash. Comparison requires independent quality evidence and equivalent workload IDs.

Media mode uses only trusted local files up to 512 MiB, installed FFmpeg/FFprobe, and bounded sample windows (generally first 30 seconds; native frames capped at 1800). No video upload or modification. External FFmpeg distribution licenses apply.

This is an original standalone community implementation. It contains no production credentials, private deployment data or third-party media. Synthetic fixture generation is included where applicable. Local tests do not certify live production, subjective media quality or external services.

## Search topics

#Benchmark #MediaPerformance #Ffmpeg #PerformanceTesting #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
