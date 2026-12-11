
document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // 1. MENGAMBIL ELEMEN HTML
    // ==========================================

    const fileInput = document.getElementById("imageInput");
    const dropZone = document.getElementById("dropZone");

    const previewCard = document.getElementById("previewCard");
    const previewElement = document.getElementById("previewImage");
    const previewCaption = document.getElementById("previewCaption");

    const fileName = document.getElementById("fileName");
    const fileSize = document.getElementById("fileSize");

    const removeButton = document.getElementById("removeImage");
    const submitButton = document.getElementById("submitButton");

    const fileInformation = document.getElementById("fileInformation");
    const clientError = document.getElementById("clientError");
    const uploadForm = document.getElementById("uploadForm");

    // Sumber gambar
    const chooseFileButton = document.getElementById("chooseFileButton");
    const openCameraButton = document.getElementById("openCameraButton");

    // Modal kamera
    const cameraModal = document.getElementById("cameraModal");
    const cameraVideo = document.getElementById("cameraVideo");
    const cameraStatus = document.getElementById("cameraStatus");

    const captureButton = document.getElementById("capturePhoto");
    const closeCameraButton = document.getElementById("closeCamera");
    const cancelCameraButton = document.getElementById("cancelCamera");
    const cameraBackdrop = document.getElementById("cameraBackdrop");

    const predictionResultSection = document.getElementById(
        "predictionResultSection"
    );


    // Pastikan elemen utama tersedia
    if (
        !fileInput ||
        !dropZone ||
        !uploadForm ||
        !cameraModal
    ) {
        console.error("Elemen halaman Deteksi tidak ditemukan.");
        return;
    }


    // ==========================================
    // 2. KONFIGURASI
    // ==========================================

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    const allowedExtensions = [
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    ];

    const maxSize = 10 * 1024 * 1024;

    let previewUrl = null;
    let cameraStream = null;


    // ==========================================
    // 3. MEMBERSIHKAN PREVIEW
    // ==========================================

    function resetImage() {

        fileInput.value = "";

        previewCard.classList.remove("show");
        fileInformation.classList.remove("show");

        previewElement.removeAttribute("src");

        if (previewUrl) {

            URL.revokeObjectURL(previewUrl);

            previewUrl = null;

        }

        submitButton.disabled = true;

        fileName.textContent = "Belum ada gambar dipilih";

        fileSize.textContent =
            "Ukuran file akan ditampilkan di sini";

        if (previewCaption) {
            previewCaption.textContent = "Gambar yang dipilih";
        }

        if (predictionResultSection) {
            predictionResultSection.hidden = true;
        }

    }


    // ==========================================
    // 4. MENAMPILKAN PESAN ERROR
    // ==========================================

    function showError(message) {

        clientError.textContent = message;

    }


    // ==========================================
    // 5. VALIDASI DAN PREVIEW GAMBAR
    // ==========================================

    function showImagePreview(file) {

        clientError.textContent = "";

        if (!file) {
            return;
        }


        const lowerName = file.name.toLowerCase();

        const validType =
            allowedTypes.includes(file.type) ||
            allowedExtensions.some(function (extension) {
                return lowerName.endsWith(extension);
            });


        // Validasi format
        if (!validType) {

            resetImage();

            showError(
                "Format gambar harus JPG, JPEG, PNG, atau WEBP."
            );

            return;

        }


        // Validasi ukuran
        if (file.size > maxSize) {

            resetImage();

            showError(
                "Ukuran gambar melebihi batas maksimal 10 MB."
            );

            return;

        }


        // Validasi file kosong
        if (file.size === 0) {

            resetImage();

            showError(
                "File gambar kosong atau tidak dapat dibaca."
            );

            return;

        }


        // Menghapus preview sebelumnya
        if (previewUrl) {

            URL.revokeObjectURL(previewUrl);

            previewUrl = null;

        }


        // Membuat URL preview baru
        previewUrl = URL.createObjectURL(file);

        previewElement.src = previewUrl;


        // Menampilkan preview
        previewCard.classList.add("show");

        fileInformation.classList.add("show");


        // Menampilkan informasi file
        fileName.textContent = file.name;

        fileSize.textContent =
            (file.size / (1024 * 1024)).toFixed(2) + " MB";


        if (previewCaption) {
            previewCaption.textContent = "Gambar yang dipilih";
        }


        // Mengaktifkan tombol upload
        submitButton.disabled = false;


        // Menyembunyikan hasil prediksi lama ketika gambar baru dipilih
        if (predictionResultSection) {
            predictionResultSection.hidden = true;
        }

    }


    // ==========================================
    // 6. UPLOAD DARI PERANGKAT
    // ==========================================

    chooseFileButton.addEventListener("click", function () {

        fileInput.click();

    });


    fileInput.addEventListener("change", function () {

        const file = this.files[0];

        showImagePreview(file);

    });


    // ==========================================
    // 7. DRAG AND DROP
    // ==========================================

    dropZone.addEventListener("click", function () {

        fileInput.click();

    });


    dropZone.addEventListener("keydown", function (event) {

        if (
            event.key === "Enter" ||
            event.key === " "
        ) {

            event.preventDefault();

            fileInput.click();

        }

    });


    dropZone.addEventListener("dragover", function (event) {

        event.preventDefault();

        dropZone.classList.add("drag-active");

    });


    dropZone.addEventListener("dragleave", function () {

        dropZone.classList.remove("drag-active");

    });


    dropZone.addEventListener("drop", function (event) {

        event.preventDefault();

        dropZone.classList.remove("drag-active");

        const file = event.dataTransfer.files[0];

        if (!file) {
            return;
        }

        const transfer = new DataTransfer();

        transfer.items.add(file);

        fileInput.files = transfer.files;

        showImagePreview(file);

    });


    // ==========================================
    // 8. MEMBUKA KAMERA
    // ==========================================

    async function startCamera() {

        clientError.textContent = "";


        // Memeriksa dukungan browser
        if (
            !navigator.mediaDevices ||
            !navigator.mediaDevices.getUserMedia
        ) {

            showError(
                "Kamera tidak didukung browser ini. " +
                "Gunakan localhost atau HTTPS."
            );

            return;

        }


        // Membuka modal kamera
        cameraModal.hidden = false;

        cameraModal.classList.add("show");

        cameraModal.setAttribute(
            "aria-hidden",
            "false"
        );

        cameraStatus.textContent =
            "Meminta izin akses kamera...";

        captureButton.disabled = true;


        try {

            // Meminta akses kamera
            cameraStream =
                await navigator.mediaDevices.getUserMedia({

                    video: {
                        facingMode: {
                            ideal: "environment"
                        }
                    },

                    audio: false

                });


            cameraVideo.srcObject = cameraStream;

            await cameraVideo.play();


            cameraStatus.textContent =
                "Kamera siap. Posisikan daun singkong di depan kamera.";

            captureButton.disabled = false;


        } catch (error) {

            console.error("Camera error:", error);


            let message =
                "Kamera tidak dapat dibuka. Periksa izin kamera pada browser.";


            if (
                error.name === "NotAllowedError" ||
                error.name === "PermissionDeniedError"
            ) {

                message =
                    "Akses kamera ditolak. Izinkan browser menggunakan kamera.";

            }

            else if (error.name === "NotFoundError") {

                message =
                    "Kamera tidak ditemukan pada perangkat ini.";

            }

            else if (error.name === "NotReadableError") {

                message =
                    "Kamera sedang digunakan aplikasi lain.";

            }


            cameraStatus.textContent = message;

            showError(message);

            captureButton.disabled = true;

        }

    }


    // ==========================================
    // 9. MENUTUP KAMERA
    // ==========================================

    function stopCamera() {

        if (cameraStream) {

            cameraStream.getTracks().forEach(function (track) {

                track.stop();

            });

            cameraStream = null;

        }


        cameraVideo.srcObject = null;


        cameraModal.classList.remove("show");

        cameraModal.hidden = true;

        cameraModal.setAttribute(
            "aria-hidden",
            "true"
        );

        captureButton.disabled = true;

        cameraStatus.textContent = "";

    }


    openCameraButton.addEventListener(
        "click",
        startCamera
    );


    closeCameraButton.addEventListener(
        "click",
        stopCamera
    );


    cancelCameraButton.addEventListener(
        "click",
        stopCamera
    );


    cameraBackdrop.addEventListener(
        "click",
        stopCamera
    );


    // Menutup modal dengan tombol Escape
    document.addEventListener("keydown", function (event) {

        if (
            event.key === "Escape" &&
            !cameraModal.hidden
        ) {

            stopCamera();

        }

    });


    // ==========================================
    // 10. MENGAMBIL FOTO DARI KAMERA
    // ==========================================

    captureButton.addEventListener("click", function () {

        if (
            !cameraStream ||
            !cameraVideo.videoWidth ||
            !cameraVideo.videoHeight
        ) {

            cameraStatus.textContent =
                "Kamera belum siap. Silakan tunggu sebentar.";

            return;

        }


        // Membuat canvas
        const canvas = document.createElement("canvas");

        canvas.width = cameraVideo.videoWidth;

        canvas.height = cameraVideo.videoHeight;


        const context = canvas.getContext("2d");

        context.drawImage(
            cameraVideo,
            0,
            0,
            canvas.width,
            canvas.height
        );


        captureButton.disabled = true;

        cameraStatus.textContent =
            "Sedang memproses hasil foto...";


        // Mengubah foto menjadi file JPEG
        canvas.toBlob(function (blob) {

            if (!blob) {

                cameraStatus.textContent =
                    "Gagal mengambil foto. Silakan coba kembali.";

                captureButton.disabled = false;

                return;

            }


            const capturedFile = new File(

                [blob],

                "cassavacare-camera-" + Date.now() + ".jpg",

                {
                    type: "image/jpeg",
                    lastModified: Date.now()
                }

            );


            // Memasukkan foto ke input upload yang sama
            const transfer = new DataTransfer();

            transfer.items.add(capturedFile);

            fileInput.files = transfer.files;


            // Menampilkan preview
            showImagePreview(capturedFile);


            // Menutup kamera
            stopCamera();


        }, "image/jpeg", 0.92);

    });


    // ==========================================
    // 11. MENGHAPUS GAMBAR PILIHAN
    // ==========================================

    removeButton.addEventListener("click", function () {

        resetImage();

        clientError.textContent = "";

    });


    // ==========================================
    // 12. VALIDASI SEBELUM UPLOAD
    // ==========================================

    uploadForm.addEventListener("submit", function (event) {

        if (!fileInput.files.length) {

            event.preventDefault();

            showError(
                "Silakan pilih gambar atau ambil foto menggunakan kamera."
            );

            return;

        }


        submitButton.disabled = true;

        submitButton.innerHTML =
            "<span>Memproses gambar...</span><span>...</span>";

    });


    // ==========================================
    // 13. MEMBERSIHKAN KAMERA DAN PREVIEW
    // ==========================================

    window.addEventListener("beforeunload", function () {

        stopCamera();


        if (previewUrl) {

            URL.revokeObjectURL(previewUrl);

            previewUrl = null;

        }

    });


});
