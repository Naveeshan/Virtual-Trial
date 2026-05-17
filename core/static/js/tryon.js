/* ==========================================================================
   Aura Virtual Try-On Canvas Studio Engine with Real-Time AI Face Tracking
   ========================================================================== */

// 1. Engine Core State Variables
const canvas = document.getElementById('tryon-canvas');
const ctx = canvas.getContext('2d');
const video = document.getElementById('webcam-feed');
const placeholder = document.getElementById('camera-placeholder');
const slidersPanel = document.getElementById('sliders-panel');

// User Selfie/Camera Background State
let bgImage = new Image();          // Static uploaded selfie image object
bgImage.src = '/static/images/model_portrait.png';
bgImage.onload = () => {
    if (placeholder) placeholder.classList.add('d-none');
    detectStaticFace();
};

let isStreaming = false;     // Webcam active streaming indicator
let streamInterval = null;   // Canvas redraw loop interval ID
let localStream = null;      // Media stream reference

// Overlay Product Layer State
let productImg = null;       // Active transparent PNG try-on product image object
let productType = 'glasses'; // 'glasses', 'hat', 'clothes', 'accessory'
let activeProductId = null;

// Matrix Overlay Transforms (Manual Offsets / Tuning Sliders)
let overlayScale = 1.0;
let overlayRotation = 0;     // Degrees (-180 to 180)
let overlayX = 0;            // Relative X adjustment
let overlayY = 0;            // Relative Y adjustment
let overlayOpacity = 1.0;

// Mouse/Touch Drag state management
let isDragging = false;
let startDragX = 0;
let startDragY = 0;

// 2. AI Landmark Tracking States (MediaPipe)
let faceMesh = null;
let activeFaceLandmarks = null; // Store tracked face landmarks for overlays
let isAiTrackingActive = false; // Indicates whether landmark tracking is actively locking on a face

// Initialize MediaPipe Face Mesh
function initFaceMesh() {
    const aiStatusBadge = document.getElementById('ai-status-badge');
    if (aiStatusBadge) {
        aiStatusBadge.className = "badge bg-dark border border-secondary px-3 py-2 rounded-pill small text-light d-flex align-items-center";
        aiStatusBadge.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1 text-primary"></i>AI: Loading...';
    }

    try {
        faceMesh = new FaceMesh({
            locateFile: (file) => {
                return `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`;
            }
        });

        faceMesh.setOptions({
            maxNumFaces: 1,
            refineLandmarks: true,
            minDetectionConfidence: 0.5,
            minTrackingConfidence: 0.5
        });

        faceMesh.onResults(onFaceMeshResults);
        
        if (aiStatusBadge) {
            aiStatusBadge.className = "badge bg-dark border border-secondary px-3 py-2 rounded-pill small text-light d-flex align-items-center";
            aiStatusBadge.innerHTML = '<i class="fa-solid fa-robot me-1 text-success"></i>AI: Ready';
        }
        
        // Trigger face detection immediately on startup for the default portrait
        setTimeout(() => {
            detectStaticFace();
        }, 1000);
    } catch (err) {
        console.error("Failed to initialize MediaPipe Face Mesh:", err);
        if (aiStatusBadge) {
            aiStatusBadge.className = "badge bg-dark border border-secondary px-3 py-2 rounded-pill small text-light d-flex align-items-center";
            aiStatusBadge.innerHTML = '<i class="fa-solid fa-circle-xmark me-1 text-danger"></i>AI: Offline';
        }
    }
}

// Automatically detect face on the loaded background image (for static selfies or model portrait)
function detectStaticFace() {
    if (faceMesh && bgImage && bgImage.complete && !isStreaming) {
        faceMesh.send({ image: bgImage })
        .catch(err => {
            console.error("Static face detection error:", err);
            redrawWorkspace();
        });
    } else {
        redrawWorkspace();
    }
}

// MediaPipe results handler
function onFaceMeshResults(results) {
    const aiStatusBadge = document.getElementById('ai-status-badge');
    if (results.multiFaceLandmarks && results.multiFaceLandmarks.length > 0) {
        activeFaceLandmarks = results.multiFaceLandmarks[0];
        isAiTrackingActive = true;
        
        if (aiStatusBadge) {
            aiStatusBadge.className = "badge bg-dark border border-cyan px-3 py-2 rounded-pill small text-light d-flex align-items-center";
            aiStatusBadge.innerHTML = '<i class="fa-solid fa-crosshairs me-1 text-cyan blink-badge"></i>AI: Face Lock';
        }
    } else {
        // If we lose face tracking during streaming, show status.
        if (isStreaming) {
            isAiTrackingActive = false;
            if (aiStatusBadge) {
                aiStatusBadge.className = "badge bg-dark border border-warning px-3 py-2 rounded-pill small text-light d-flex align-items-center";
                aiStatusBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation me-1 text-warning"></i>AI: Searching...';
            }
        }
    }
    
    // Refresh Canvas
    redrawWorkspace();
}

// ==========================================================================
// 3. Product Swappings & Dynamic Selection
// ==========================================================================
function selectTryonProduct(id, name, price, tryonImageUrl, type) {
    activeProductId = id;
    productType = type;
    
    // Load Transparent overlay Image
    productImg = new Image();
    productImg.crossOrigin = 'anonymous'; // prevent tainted canvas
    productImg.src = tryonImageUrl;
    
    productImg.onload = () => {
        // Auto reset slider states to default templates for the category
        resetSlidersForCategory(type);
        
        // If AI tracking is active and we are in static mode, trigger redetection
        if (faceMesh && !isStreaming && bgImage && bgImage.complete) {
            detectStaticFace();
        } else {
            redrawWorkspace();
        }
        
        // Show tuning sliders and summary card
        slidersPanel.style.display = 'block';
        
        const activeCard = document.getElementById('active-item-card');
        activeCard.style.display = 'block';
        document.getElementById('active-item-name').innerText = name;
        document.getElementById('active-item-price').innerText = price;
        document.getElementById('active-item-cart-link').href = `/cart/add/${id}/`;
        
        showToast(`Applied ${name} overlay. Fit it on your screen!`, 'success');
    };
    
    productImg.onerror = () => {
        showToast("Error loading transparent product overlay graphic.", "danger");
    };
}

function resetSlidersForCategory(type) {
    overlayScale = 1.0;
    overlayRotation = 0;
    overlayX = 0;
    overlayY = 0;
    
    // Fine-tuning offsets presets relative to mapped landmarks
    if (type === 'hat') {
        overlayY = -10; // Slight fine-tune offset
        overlayScale = 1.0;
    } else if (type === 'clothes') {
        overlayY = 0;
        overlayScale = 1.0;
    } else if (type === 'accessory') {
        overlayY = 0;
        overlayScale = 1.0;
    } else {
        overlayY = 0;
        overlayScale = 1.0;
    }

    // Refresh UI Sliders values
    document.getElementById('slider-scale').value = overlayScale;
    document.getElementById('scale-val').innerText = `${overlayScale.toFixed(2)}x`;
    
    document.getElementById('slider-rotate').value = overlayRotation;
    document.getElementById('rotate-val').innerText = `${overlayRotation}°`;
    
    document.getElementById('slider-x').value = overlayX;
    document.getElementById('x-val').innerText = `${overlayX}px`;
    
    document.getElementById('slider-y').value = overlayY;
    document.getElementById('y-val').innerText = `${overlayY}px`;
}

// ==========================================================================
// 4. Webcam Live Sync Systems
// ==========================================================================
function toggleWebcam() {
    if (isStreaming) {
        stopWebcam();
        showToast("Camera stream stopped.", "warning");
    } else {
        startWebcam();
    }
}

function startWebcam() {
    placeholder.classList.add('d-none');
    bgImage = null; // Clear static file upload
    activeFaceLandmarks = null;
    isAiTrackingActive = false;
    
    const constraints = {
        video: { width: 640, height: 480, facingMode: "user" },
        audio: false
    };
    
    navigator.mediaDevices.getUserMedia(constraints)
    .then(stream => {
        localStream = stream;
        video.srcObject = stream;
        video.play();
        isStreaming = true;
        document.getElementById('btn-camera').innerText = "Stop Camera";
        document.getElementById('btn-camera').className = "btn btn-cyan rounded-pill px-3 py-2 small fw-medium";
        
        // Start MediaPipe Live Feed Processing Loop
        streamInterval = setInterval(async () => {
            if (video.readyState >= 2) { // HAVE_CURRENT_DATA or higher
                if (faceMesh) {
                    try {
                        await faceMesh.send({ image: video });
                    } catch (err) {
                        console.error("MediaPipe FaceMesh live frame send failed:", err);
                        redrawWorkspace(); // Fallback drawing
                    }
                } else {
                    redrawWorkspace();
                }
            } else {
                redrawWorkspace();
            }
        }, 40); // ~25 FPS live loop
        
        showToast("Webcam connected successfully!", "success");
    })
    .catch(err => {
        console.error("Camera access blocked:", err);
        placeholder.classList.remove('d-none');
        showToast("Cannot access camera. Please upload a selfie photo instead!", "danger");
    });
}

function stopWebcam() {
    isStreaming = false;
    document.getElementById('btn-camera').innerText = "Start Camera";
    document.getElementById('btn-camera').className = "btn btn-outline-cyan rounded-pill px-3 py-2 small fw-medium";
    
    if (streamInterval) {
        clearInterval(streamInterval);
        streamInterval = null;
    }
    
    if (localStream) {
        localStream.getTracks().forEach(track => track.stop());
        localStream = null;
    }
    
    video.srcObject = null;
    placeholder.classList.remove('d-none');
    
    // Clear AI lock, revert to default model portrait
    activeFaceLandmarks = null;
    isAiTrackingActive = false;
    
    const aiStatusBadge = document.getElementById('ai-status-badge');
    if (aiStatusBadge) {
        aiStatusBadge.className = "badge bg-dark border border-secondary px-3 py-2 rounded-pill small text-light d-flex align-items-center";
        aiStatusBadge.innerHTML = '<i class="fa-solid fa-robot me-1 text-secondary"></i>AI: Offline';
    }

    resetCanvas();
}

function snapSelfie() {
    if (!isStreaming) {
        showToast("Webcam is not active. Start camera first!", "warning");
        return;
    }
    
    // Create static image from active video frame
    const tempCanvas = document.createElement('canvas');
    tempCanvas.width = canvas.width;
    tempCanvas.height = canvas.height;
    const tempCtx = tempCanvas.getContext('2d');
    tempCtx.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    bgImage = new Image();
    bgImage.src = tempCanvas.toDataURL('image/png');
    
    bgImage.onload = () => {
        stopWebcam(); // Turn off camera stream, transition to static background
        placeholder.classList.add('d-none');
        
        // Trigger landmark extraction once on snapped selfie
        setTimeout(() => {
            detectStaticFace();
        }, 100);
        showToast("Photo captured! AI tracking locking onto snap...", "success");
    };
}

// ==========================================================================
// 5. Manual Portrait Files Uploading
// ==========================================================================
function uploadPhoto(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const reader = new FileReader();
    reader.onload = (e) => {
        bgImage = new Image();
        bgImage.src = e.target.result;
        
        bgImage.onload = () => {
            stopWebcam(); // Turn off camera if active
            placeholder.classList.add('d-none');
            
            // Trigger landmark extraction once on uploaded selfie
            setTimeout(() => {
                detectStaticFace();
            }, 100);
            showToast("Selfie loaded successfully! Syncing AI tracking...", "success");
        };
    };
    reader.readAsDataURL(file);
}

function resetCanvas() {
    // Reset to default model portrait
    bgImage = new Image();
    bgImage.src = '/static/images/model_portrait.png';
    bgImage.onload = () => {
        placeholder.classList.add('d-none');
        detectStaticFace();
    };
    
    // Clear selections
    overlayScale = 1.0;
    overlayRotation = 0;
    overlayX = 0;
    overlayY = 0;
    
    showToast("Workspace has been reset to model standby portrait.", "warning");
}

// ==========================================================================
// 6. Canvas Compositing & Redraw Loop (With AI Fitting)
// ==========================================================================
function redrawWorkspace() {
    // Clear canvas frame
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw background layer: either live video stream, static uploaded photo, or default model portrait
    if (isStreaming) {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    } else if (bgImage && bgImage.complete) {
        ctx.drawImage(bgImage, 0, 0, canvas.width, canvas.height);
    } else {
        // Draw elegant dark-gradient placeholder backdrop if loading
        const grad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
        grad.addColorStop(0, '#111827');
        grad.addColorStop(1, '#030712');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);
    }
    
    // Draw overlaid active trial product image
    if (productImg && productImg.complete) {
        ctx.save();
        
        // Bounding calculation default parameters (fallback)
        let drawX = canvas.width / 2 + overlayX;
        let drawY = canvas.height / 2 + overlayY;
        let drawWidth = productImg.width * overlayScale;
        let drawHeight = productImg.height * overlayScale;
        let drawRotation = overlayRotation * Math.PI / 180;
        
        // -------------------------------------------------------------
        // DYNAMIC FACE LANDMARK TRACKING (MediaPipe override)
        // -------------------------------------------------------------
        if (isAiTrackingActive && activeFaceLandmarks) {
            const landmarks = activeFaceLandmarks;
            
            // Map 3D points to 2D Canvas coordinate space
            const getCanvasPt = (idx) => {
                return {
                    x: landmarks[idx].x * canvas.width,
                    y: landmarks[idx].y * canvas.height,
                    z: landmarks[idx].z * canvas.width
                };
            };
            
            try {
                if (productType === 'glasses') {
                    // Left Eye corner landmarks: 33 (outer), 133 (inner)
                    // Right Eye corner landmarks: 362 (inner), 263 (outer)
                    const leftOuter = getCanvasPt(33);
                    const leftInner = getCanvasPt(133);
                    const rightInner = getCanvasPt(362);
                    const rightOuter = getCanvasPt(263);
                    
                    const leftEyeCenter = {
                        x: (leftOuter.x + leftInner.x) / 2,
                        y: (leftOuter.y + leftInner.y) / 2
                    };
                    const rightEyeCenter = {
                        x: (rightInner.x + rightOuter.x) / 2,
                        y: (rightInner.y + rightOuter.y) / 2
                    };
                    
                    // Scale according to eyeball distance
                    const eyeDistance = Math.sqrt(
                        Math.pow(rightEyeCenter.x - leftEyeCenter.x, 2) + 
                        Math.pow(rightEyeCenter.y - leftEyeCenter.y, 2)
                    );
                    
                    // Sit on the nose bridge center
                    const midpointX = (leftEyeCenter.x + rightEyeCenter.x) / 2;
                    const midpointY = (leftEyeCenter.y + rightEyeCenter.y) / 2;
                    
                    // Base size scaled by eye distance
                    drawWidth = eyeDistance * 2.35 * overlayScale;
                    drawHeight = drawWidth * (productImg.height / productImg.width);
                    
                    // Apply fine tuning sliders on top of tracking!
                    drawX = midpointX + (overlayX * overlayScale);
                    drawY = midpointY + (eyeDistance * 0.08) + (overlayY * overlayScale);
                    
                    // Compute rotation angle
                    drawRotation = Math.atan2(rightEyeCenter.y - leftEyeCenter.y, rightEyeCenter.x - leftEyeCenter.x) + (overlayRotation * Math.PI / 180);
                    
                } else if (productType === 'hat') {
                    // Forehead point: Landmark 10
                    // Outer cheek bones to establish face width: landmarks 234 (left), 454 (right)
                    const forehead = getCanvasPt(10);
                    const leftCheek = getCanvasPt(234);
                    const rightCheek = getCanvasPt(454);
                    
                    const faceWidth = Math.sqrt(
                        Math.pow(rightCheek.x - leftCheek.x, 2) + 
                        Math.pow(rightCheek.y - leftCheek.y, 2)
                    );
                    
                    const leftEye = getCanvasPt(33);
                    const rightEye = getCanvasPt(263);
                    const headTilt = Math.atan2(rightEye.y - leftEye.y, rightEye.x - leftEye.x);
                    
                    drawWidth = faceWidth * 1.5 * overlayScale;
                    drawHeight = drawWidth * (productImg.height / productImg.width);
                    
                    // Position above forehead center
                    drawX = forehead.x + (overlayX * overlayScale);
                    drawY = forehead.y - (faceWidth * 0.38) + (overlayY * overlayScale);
                    drawRotation = headTilt + (overlayRotation * Math.PI / 180);
                    
                } else if (productType === 'accessory') {
                    // Necklaces sit below the chin tip (landmark 152)
                    const chin = getCanvasPt(152);
                    const leftCheek = getCanvasPt(234);
                    const rightCheek = getCanvasPt(454);
                    
                    const faceWidth = Math.sqrt(
                        Math.pow(rightCheek.x - leftCheek.x, 2) + 
                        Math.pow(rightCheek.y - leftCheek.y, 2)
                    );
                    
                    const leftEye = getCanvasPt(33);
                    const rightEye = getCanvasPt(263);
                    const headTilt = Math.atan2(rightEye.y - leftEye.y, rightEye.x - leftEye.x);
                    
                    drawWidth = faceWidth * 1.15 * overlayScale;
                    drawHeight = drawWidth * (productImg.height / productImg.width);
                    
                    drawX = chin.x + (overlayX * overlayScale);
                    drawY = chin.y + (faceWidth * 0.38) + (overlayY * overlayScale);
                    drawRotation = headTilt + (overlayRotation * Math.PI / 180);
                    
                } else if (productType === 'clothes') {
                    // Shirts are anchored far below the chin tip
                    const chin = getCanvasPt(152);
                    const leftCheek = getCanvasPt(234);
                    const rightCheek = getCanvasPt(454);
                    
                    const faceWidth = Math.sqrt(
                        Math.pow(rightCheek.x - leftCheek.x, 2) + 
                        Math.pow(rightCheek.y - leftCheek.y, 2)
                    );
                    
                    const leftEye = getCanvasPt(33);
                    const rightEye = getCanvasPt(263);
                    const headTilt = Math.atan2(rightEye.y - leftEye.y, rightEye.x - leftEye.x);
                    
                    drawWidth = faceWidth * 3.0 * overlayScale;
                    drawHeight = drawWidth * (productImg.height / productImg.width);
                    
                    drawX = chin.x + (overlayX * overlayScale);
                    drawY = chin.y + (faceWidth * 1.05) + (overlayY * overlayScale);
                    // Dampen clothes rotation
                    drawRotation = (headTilt * 0.5) + (overlayRotation * Math.PI / 180);
                }
            } catch (err) {
                console.error("AI dynamic landmark drawing override failed, falling back to manual coordinate mode:", err);
            }
        }
        
        // Translate coordinate matrix center for scale and rot pivots
        ctx.translate(drawX, drawY);
        ctx.rotate(drawRotation);
        
        // Draw the product image
        ctx.globalAlpha = overlayOpacity;
        ctx.drawImage(
            productImg, 
            -drawWidth / 2, 
            -drawHeight / 2, 
            drawWidth, 
            drawHeight
        );
        
        // Glass Reflection filter on Eyewear selection
        if (productType === 'glasses') {
            ctx.fillStyle = "rgba(255, 255, 255, 0.16)";
            
            // Left lens diagonal glare slash
            ctx.beginPath();
            ctx.moveTo(-drawWidth / 3.4, -drawHeight / 3);
            ctx.lineTo(-drawWidth / 4.4, -drawHeight / 3);
            ctx.lineTo(-drawWidth / 5.4, drawHeight / 3);
            ctx.lineTo(-drawWidth / 4.2, drawHeight / 3);
            ctx.closePath();
            ctx.fill();
            
            // Right lens diagonal glare slash
            ctx.beginPath();
            ctx.moveTo(drawWidth / 5.4, -drawHeight / 3);
            ctx.lineTo(drawWidth / 4.2, -drawHeight / 3);
            ctx.lineTo(drawWidth / 3.4, drawHeight / 3);
            ctx.lineTo(drawWidth / 4.4, drawHeight / 3);
            ctx.closePath();
            ctx.fill();
        }
        
        ctx.restore();
    }
}

// ==========================================================================
// 7. Interactive fine tuner sliders triggers
// ==========================================================================
function updateOverlayScale(val) {
    overlayScale = parseFloat(val);
    document.getElementById('scale-val').innerText = `${overlayScale.toFixed(2)}x`;
    if (!isStreaming) redrawWorkspace();
}

function updateOverlayRotation(val) {
    overlayRotation = parseInt(val);
    document.getElementById('rotate-val').innerText = `${overlayRotation}°`;
    if (!isStreaming) redrawWorkspace();
}

function updateOverlayX(val) {
    overlayX = parseInt(val);
    document.getElementById('x-val').innerText = `${overlayX}px`;
    if (!isStreaming) redrawWorkspace();
}

// ==========================================================================
// 8. Drag-and-Drop Touch/Mouse Controllers
// ==========================================================================
canvas.addEventListener('mousedown', startDrag);
canvas.addEventListener('mousemove', dragOverlay);
canvas.addEventListener('mouseup', stopDrag);
canvas.addEventListener('mouseleave', stopDrag);

// Mobile Touch support
canvas.addEventListener('touchstart', (e) => {
    const touch = e.touches[0];
    const mouseEvent = new MouseEvent("mousedown", {
        clientX: touch.clientX,
        clientY: touch.clientY
    });
    canvas.dispatchEvent(mouseEvent);
}, { passive: true });

canvas.addEventListener('touchmove', (e) => {
    const touch = e.touches[0];
    const mouseEvent = new MouseEvent("mousemove", {
        clientX: touch.clientX,
        clientY: touch.clientY
    });
    canvas.dispatchEvent(mouseEvent);
}, { passive: true });

canvas.addEventListener('touchend', () => {
    const mouseEvent = new MouseEvent("mouseup", {});
    canvas.dispatchEvent(mouseEvent);
}, { passive: true });

function getCanvasMouseCoords(event) {
    const rect = canvas.getBoundingClientRect();
    const x = (event.clientX - rect.left) * (canvas.width / rect.width);
    const y = (event.clientY - rect.top) * (canvas.height / rect.height);
    return { x, y };
}

function startDrag(event) {
    if (!productImg) return;
    
    const coords = getCanvasMouseCoords(event);
    
    // Bounding Box Check - Is click within overlay boundaries?
    const centerX = canvas.width / 2 + overlayX;
    const centerY = canvas.height / 2 + overlayY;
    const oWidth = productImg.width * overlayScale;
    const oHeight = productImg.height * overlayScale;
    
    const minX = centerX - oWidth / 2;
    const maxX = centerX + oWidth / 2;
    const minY = centerY - oHeight / 2;
    const maxY = centerY + oHeight / 2;
    
    if (coords.x >= minX && coords.x <= maxX && coords.y >= minY && coords.y <= maxY) {
        isDragging = true;
        startDragX = coords.x - overlayX;
        startDragY = coords.y - overlayY;
        canvas.style.cursor = 'grabbing';
    }
}

function dragOverlay(event) {
    if (!isDragging) return;
    
    const coords = getCanvasMouseCoords(event);
    overlayX = Math.round(coords.x - startDragX);
    overlayY = Math.round(coords.y - startDragY);
    
    // Bound calculations to prevent dragging completely out of view
    overlayX = Math.max(-300, Math.min(300, overlayX));
    overlayY = Math.max(-300, Math.min(300, overlayY));
    
    // Refresh slider values in GUI
    document.getElementById('slider-x').value = overlayX;
    document.getElementById('x-val').innerText = `${overlayX}px`;
    
    document.getElementById('slider-y').value = overlayY;
    document.getElementById('y-val').innerText = `${overlayY}px`;
    
    if (!isStreaming) redrawWorkspace();
}

function stopDrag() {
    isDragging = false;
    canvas.style.cursor = 'default';
}

// ==========================================================================
// 9. Snap and Download Snapshot
// ==========================================================================
function downloadResult() {
    if (!productImg) {
        showToast("Apply a trial product before snapping photos!", "warning");
        return;
    }
    
    // Get Data URL of active composited canvas
    const dataURL = canvas.toDataURL('image/png');
    
    const anchor = document.createElement('a');
    anchor.href = dataURL;
    anchor.download = 'aura_tryon_fitting.png';
    document.body.appendChild(anchor);
    anchor.click();
    document.body.removeChild(anchor);
    
    showToast("Snapshot downloaded successfully! Save it to your computer.", "success");
}

// Helper Toast Alert dispatcher
function showToast(message, type) {
    const toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) return;
    
    const id = 'toast-' + Math.random().toString(36).substr(2, 9);
    let icon = '<i class="fa-solid fa-circle-info me-2"></i>';
    if (type === 'success') icon = '<i class="fa-solid fa-circle-check me-2"></i>';
    if (type === 'warning') icon = '<i class="fa-solid fa-triangle-exclamation me-2"></i>';
    if (type === 'danger') icon = '<i class="fa-solid fa-circle-xmark me-2"></i>';

    const toastHtml = `
        <div id="${id}" class="toast align-items-center text-white bg-${type || 'primary'} border-0 shadow-lg" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    ${icon} ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = document.getElementById(id);
    const bsToast = new bootstrap.Toast(toastElement, { delay: 4000 });
    bsToast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

// Start Face Mesh on startup
window.addEventListener('DOMContentLoaded', () => {
    initFaceMesh();
});
