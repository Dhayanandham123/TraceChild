const video = document.getElementById('webcam');
const overlay = document.getElementById('overlay');
const confidenceText = document.getElementById('confidence');
const ctx = overlay.getContext('2d');


navigator.mediaDevices.getUserMedia({ video: true })
  .then((stream) => {
    video.srcObject = stream;
  })
  .catch((err) => {
    console.error("Webcam error:", err);
  });

setInterval(() => {
  if (video.readyState === video.HAVE_ENOUGH_DATA) {
    ctx.drawImage(video, 0, 0, overlay.width, overlay.height);
    const dataURL = overlay.toDataURL('image/jpeg');

    fetch('/match_webcam', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ frame: dataURL })
    })
    .then(res => res.json())
    .then(data => {
      confidenceText.textContent = `${data.confidence}%`;
    })
    .catch(err => {
      console.error("Matching error:", err);
    });
  }
}, 3000); // every 3 seconds
