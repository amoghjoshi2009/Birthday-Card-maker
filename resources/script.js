const encryptedBase64 = "{{ENCRYPTED_BLOB}}";
const totalPages = {{TOTAL_PAGES}};
const audioSrc = "{{AUDIO_SRC}}";
let currentPage = 1;
let audioPlayer = null;
let isPlaying = false;

async function unlock() {
    const password = document.getElementById('passInput').value;
    const errorDiv = document.getElementById('error');
    const unlockBtn = document.getElementById('unlockBtn');
    
    if (!password) { errorDiv.innerText = "Password required!"; return; }
    
    unlockBtn.innerHTML = 'Unlock...';
    unlockBtn.disabled = true;
    await new Promise(r => setTimeout(r, 100));

    try {
        const combined = Uint8Array.from(atob(encryptedBase64), c => c.charCodeAt(0));
        const salt = combined.slice(0, 16);
        const iv = combined.slice(16, 28);
        const ciphertext = combined.slice(28);

        const enc = new TextEncoder();
        const keyMaterial = await crypto.subtle.importKey("raw", enc.encode(password), "PBKDF2", false, ["deriveKey"]);
        const key = await crypto.subtle.deriveKey({ name: "PBKDF2", salt: salt, iterations: 100000, hash: "SHA-256" }, keyMaterial, { name: "AES-GCM", length: 128 }, false, ["decrypt"]);
        const decrypted = await crypto.subtle.decrypt({ name: "AES-GCM", iv: iv }, key, ciphertext);
        
        document.getElementById('app-content').innerHTML = new TextDecoder().decode(decrypted);
        
        // Remove Login
        const login = document.getElementById('login-screen');
        login.style.opacity = '0';
        setTimeout(() => login.remove(), 500);
        
        // Initialize Features
        initSwipe();
        updateUI();
        initAudio();
        {{EFFECTS_JS}}

    } catch (e) {
        console.error(e);
        errorDiv.innerText = "Wrong password!";
        unlockBtn.innerHTML = 'Unlock';
        unlockBtn.disabled = false;
    }
}

// --- Audio Logic ---
function initAudio() {
    if (!audioSrc) return;
    audioPlayer = new Audio(audioSrc);
    audioPlayer.loop = true;
    
    const btn = document.createElement('div');
    btn.id = 'music-control';
    btn.innerHTML = '🎵';
    btn.onclick = toggleAudio;
    document.body.appendChild(btn);
    
    // Auto-play attempt
    audioPlayer.play().then(() => { isPlaying = true; }).catch(() => { 
        console.log("Autoplay blocked, waiting for interaction");
        btn.innerHTML = '🔇';
    });
}

function toggleAudio() {
    if(!audioPlayer) return;
    const btn = document.getElementById('music-control');
    if(isPlaying) {
        audioPlayer.pause();
        btn.innerHTML = '🔇';
    } else {
        audioPlayer.play();
        btn.innerHTML = '🎵';
    }
    isPlaying = !isPlaying;
}

// --- Navigation ---
function changePage(dir) {
    const next = currentPage + dir;
    if(next < 1 || next > totalPages) return;
    
    const currEl = document.getElementById(`page${currentPage}`);
    const nextEl = document.getElementById(`page${next}`);
    
    if(currEl) currEl.classList.remove('active');
    if(nextEl) nextEl.classList.add('active');
    
    currentPage = next;
    updateUI();
}

function updateUI() {
    const pct = ((currentPage - 1) / (totalPages - 1)) * 100;
    const bar = document.getElementById('progress');
    if(bar) bar.style.width = pct + '%';

    const prev = document.getElementById('prevBtn');
    const next = document.getElementById('nextBtn');
    if(prev) prev.classList.toggle('hidden', currentPage === 1);
    if(next) next.classList.toggle('hidden', currentPage === totalPages);
}

function initSwipe() {
    let touchStartX = 0;
    const content = document.getElementById('app-content');
    content.addEventListener('touchstart', e => { touchStartX = e.changedTouches[0].screenX; }, false);
    content.addEventListener('touchend', e => {
        if (e.changedTouches[0].screenX < touchStartX - 50) changePage(1);
        if (e.changedTouches[0].screenX > touchStartX + 50) changePage(-1);
    }, false);
}

// --- Particle Effects (Simple JS) ---
function createParticles(type) {
    const canvas = document.createElement('canvas');
    canvas.id = 'effects-canvas';
    document.body.appendChild(canvas);
    const ctx = canvas.getContext('2d');
    
    let width = window.innerWidth;
    let height = window.innerHeight;
    canvas.width = width; canvas.height = height;
    
    const particles = [];
    const symbols = {
        'confetti': ['🟥', '🟦', '🟨', '🟩', '🟧'],
        'hearts': ['❤️', '💖', '💕', '💗'],
        'snow': ['❄️', '❅', '❆'],
        'balloons': ['🎈', '🟠', '🔵']
    };
    
    const selectedSymbols = symbols[type] || symbols['confetti'];
    
    for(let i=0; i<50; i++) {
        particles.push({
            x: Math.random() * width,
            y: Math.random() * height - height,
            speed: Math.random() * 3 + 1,
            text: selectedSymbols[Math.floor(Math.random() * selectedSymbols.length)],
            size: Math.random() * 15 + 10
        });
    }
    
    function animate() {
        ctx.clearRect(0, 0, width, height);
        particles.forEach(p => {
            p.y += p.speed;
            if(p.y > height) p.y = -50;
            ctx.font = `${p.size}px Arial`;
            ctx.fillText(p.text, p.x, p.y);
        });
        requestAnimationFrame(animate);
    }
    animate();
    
    window.addEventListener('resize', () => {
        width = window.innerWidth; height = window.innerHeight;
        canvas.width = width; canvas.height = height;
    });
}