# Record Smart Intersection Events with Stream Manager

The optional **Stream Manager overlay** records the original camera streams whenever a
pedestrian jaywalks, that is, enters the `NOPED` (no-pedestrian) region of the scene. Each event
is kept as a recording in Stream Manager, so you keep video evidence without recording the
cameras all the time.

The overlay adds:

- **RTSP server** (`rtsp-server`, `rtsp-stream-1..4`): loops the four sample videos into
  `rtsp://rtsp-server:8554/camera1..camera4`. The DL Streamer Pipeline Server and Stream Manager
  both read these streams.
- **Stream Manager** (`stream-manager`): an Intel microservice that keeps a short rolling buffer
  of each stream and records video on request.
- **Event Recording flow** (Node-RED): subscribes to the SceneScape region events and starts and
  stops Stream Manager recordings through its REST API.

## Enable the overlay

Run the commands from the `metro-vision-ai-app-recipe` directory:

```bash
./install.sh smart-intersection-sm
docker compose up -d
```

To go back to the default application, run `./install.sh smart-intersection` again.

## How it works

1. At startup, the Event Recording flow registers each camera in Stream Manager
   (`POST /v1/streams`). Stream Manager keeps the last `SM_BUFFER_LENGTH` seconds of each stream.
2. The flow subscribes to `scenescape/event/region/+/+/objects`. A jaywalking event is active
   while the `NOPED` region reports `counts.pedestrian > 0`.
3. Once the event has lasted `JAYWALK_MIN_DWELL_SEC`, the flow starts a recording
   (`POST /v1/records/start`) on every camera that sees a pedestrian, according to the object
   `visibility`. Each recording starts `PRE_EVENT_DURATION` seconds before the event started.
4. When the region reports `counts.pedestrian = 0`, or a camera no longer sees a pedestrian, the
   flow waits `POST_EVENT_DURATION` seconds and then stops that camera's recording
   (`POST /v1/records/stop`). A pedestrian who returns within that time keeps the same recording.
5. Recordings longer than `MAX_RECORD_DURATION` are split into segments.

![Jaywalking event recording flow](./_assets/smart-intersection-event-recording.png)

Each recording carries metadata that can be used to search for it, for example:

```json
{"source": "smart-intersection", "event": "jaywalking", "scene": "Intersection-Demo",
 "region": "NOPED", "camera": "camera2", "trigger_object_id": "<scenescape object id>",
 "pedestrian_count": 1, "segment": 0}
```

## List and download recordings

Recordings are kept in the `stream-manager-data` Docker volume. No port is published to the
host, so query Stream Manager from inside the Docker network:

```bash
docker compose exec node-red curl -s --noproxy '*' \
  "http://stream-manager:8080/v1/records?metadata%5Bevent%5D=jaywalking&state=ready"
```

Download a recording as MP4 with `GET /v1/retrieve/<recording_id>/clip?start_ts=<start_ts>&duration=<seconds>`.
The requested interval must lie inside the recording.

- Recordings are not deleted automatically. When the storage quota (10 GiB by default) is full,
  new recordings fail with `507 storage_full`. Remove old ones with `DELETE /v1/records/<id>`.
- `docker compose down -v` and `./install.sh` remove the volume and every recording in it.

## Configure the recording

Edit the values in the `.env` file in the `metro-vision-ai-app-recipe` directory, then run
`docker compose up -d`.

| Variable | Default | Description |
|----------|---------|-------------|
| `JAYWALK_REGION` | `NOPED` | SceneScape region that triggers recording. |
| `JAYWALK_MIN_DWELL_SEC` | `1` | Seconds a pedestrian must be in the region before recording starts. Filters out short false detections. |
| `JAYWALK_CAMERAS` | all four | Cameras that may record. Of these, only the ones that see the pedestrian record; all of them record when the events carry no `visibility`. |
| `PRE_EVENT_DURATION` | `5` | Seconds of footage kept before the event started. Must not exceed `SM_BUFFER_LENGTH`. |
| `POST_EVENT_DURATION` | `3` | Seconds recorded after the last pedestrian leaves. |
| `MAX_RECORD_DURATION` | `300` | Length at which a recording is split into a new segment. `0` means no limit. |
| `SM_BUFFER_LENGTH` | `30` | Seconds of rolling history Stream Manager keeps per stream (5 to 300). |
| `RTSP_FEEDER_CODEC_ARGS` | libx264, keyframe every 30 frames | ffmpeg arguments for the looped sample videos. Stream Manager needs regular keyframes. |

## Limitations

- **Stream requirements.** Stream Manager accepts only RTSP or RTSPS streams with one H.264 or
  H.265 video track, regular keyframes, NTP-based timestamps and no credentials in the URL.
- **Event source.** Recording depends on the SceneScape region events. If they stop for
  3 seconds during an event, the event is treated as ended and its recordings are stopped.
  Recording starts again, as a new event, when the region events resume.
- **No authentication.** Stream Manager has no authentication or TLS and is only reachable
  inside the Docker network.
- **Resources.** Allow about 1 GB of shared memory and about one more CPU core for re-encoding
  the sample videos. A 12-second recording is about 4 MB.
