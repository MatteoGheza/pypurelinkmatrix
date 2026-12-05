# PyPureLink Matrix Examples
---

Available examples:
- [example_video.py](./example_video.py)        Video matrix control
- [example_audio.py](./example_audio.py)        Audio output configuration
- [example_edid.py](./example_edid.py)         EDID profile management
- [example_network.py](./example_network.py)      Network configuration
- [example_system.py](./example_system.py)       System administration
- [example_status.py](./example_status.py)       Query device status
- [example_connect.py](./example_connect.py)      Connection examples
- [example_workflow.py](./example_workflow.py)     Conference room setup
- [example_status_update.py](./example_status_update.py) Real-time monitoring
- [advanced_monitoring.py](./advanced_monitoring.py)   Advanced status monitoring
- [dump_raw_status.py](./dump_raw_status.py)     Raw status blocks vs. parsed values (read-only, for debugging)

Each example is self-contained and can be run independently. They read the device address
and credentials from a `.env` file (see `.env.example`) and need `python-dotenv`.
See the docstring at the top of each file for details.
