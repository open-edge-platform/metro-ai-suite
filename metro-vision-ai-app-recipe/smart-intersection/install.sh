#!/bin/bash -e

docker run --rm -t \
    -e http_proxy -e https_proxy -e no_proxy \
    -v $(pwd)/init.sh:/init.sh \
    -v $(pwd)/src:/src \
    docker.io/library/python:3.12 bash init.sh

# if ENABLE_TC=true is set, configure TC network settings and create resolv.conf for DNS relay
if [ "${ENABLE_TC}" = "true" ]; then
    ./tc-setup.sh
    TC_DEVICE_OVERLAYS=""
    if [ "${TC_SI_TARGET_DEVICE}" = "GPU" ]; then
        TC_DEVICE_OVERLAYS="-f ../tc-gpu-overlay.yml"
    elif [ "${TC_SI_TARGET_DEVICE}" = "NPU" ]; then
        TC_DEVICE_OVERLAYS="-f ../tc-gpu-overlay.yml -f ../tc-npu-overlay.yml"
    fi
    docker compose -f ../compose-scenescape.yml -f ../tc-overlay-deps.yml ${TC_DEVICE_OVERLAYS} config \
        --no-interpolate --no-normalize --no-path-resolution --no-env-resolution \
        > ../docker-compose.yml
fi

# Stream Manager overlay ("./install.sh smart-intersection-sm"): event clip recording.
# The pipelines read the looped RTSP streams that Stream Manager also records.
if [ "${ENABLE_STREAM_MANAGER:-false}" = "true" ]; then
    SED_ARGS=()
    for cam in north:camera1 east:camera2 south:camera3 west:camera4; do
        SED_ARGS+=(-e "s#multifilesrc loop=true location=/home/pipeline-server/videos/1122${cam%%:*}_h264.ts#rtspsrc location=rtsp://rtsp-server:8554/${cam##*:} protocols=tcp#g")
    done
    sed "${SED_ARGS[@]}" src/dlstreamer-pipeline-server/config.json > src/dlstreamer-pipeline-server/config-rtsp.json
    if ! (cd .. && docker compose -f docker-compose.yml -f smart-intersection/compose-stream-manager-overlay.yml config \
        --no-interpolate --no-normalize --no-path-resolution --no-env-resolution > docker-compose.yml.tmp); then
        rm -f ../docker-compose.yml.tmp
        echo "Error: failed to merge the Stream Manager overlay into docker-compose.yml"
        exit 1
    fi
    mv ../docker-compose.yml.tmp ../docker-compose.yml
fi

sudo chown -R $USER:$USER src/secrets

mkdir -p src/nginx/ssl
cd src/nginx/ssl
if [ ! -f server.key ] || [ ! -f server.crt ]; then
    echo "Generate self-signed certificate..."
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout server.key -out server.crt -subj "/C=US/ST=CA/L=San Francisco/O=Intel/OU=Edge AI/CN=localhost"
    chown -R "$(id -u):$(id -g)" server.key server.crt 2>/dev/null || true
fi
