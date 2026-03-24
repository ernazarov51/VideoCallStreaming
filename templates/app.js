const ws = new WebSocket("ws://localhost:8000/ws/");
const pc = new RTCPeerConnection({
    iceServers: [{ urls: "stun:stun.l.google.com:19302" }]
});

const localVideo = document.getElementById("localVideo");
const remoteVideo = document.getElementById("remoteVideo");

navigator.mediaDevices.getUserMedia({ video: true, audio: true })
.then(stream => {
    localVideo.srcObject = stream;

    stream.getTracks().forEach(track => {
        pc.addTrack(track, stream);
    });
});

// Remote stream
pc.ontrack = event => {
    remoteVideo.srcObject = event.streams[0];
};

// ICE candidate
pc.onicecandidate = event => {
    if (event.candidate) {
        ws.send(JSON.stringify({
            type: "candidate",
            candidate: event.candidate
        }));
    }
};

// WebSocket message
ws.onmessage = async (message) => {
    const data = JSON.parse(message.data);

    if (data.type === "offer") {
        await pc.setRemoteDescription(data.offer);
        const answer = await pc.createAnswer();
        await pc.setLocalDescription(answer);

        ws.send(JSON.stringify({
            type: "answer",
            answer: answer
        }));
    }

    if (data.type === "answer") {
        await pc.setRemoteDescription(data.answer);
    }

    if (data.type === "candidate") {
        await pc.addIceCandidate(data.candidate);
    }
};

// Create offer
ws.onopen = async () => {
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);

    ws.send(JSON.stringify({
        type: "offer",
        offer: offer
    }));
};