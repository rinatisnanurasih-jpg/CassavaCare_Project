(() => {

    const toggle = document.getElementById("mobileMenuToggle");
    const drawer = document.getElementById("mobileDrawer");
    const backdrop = document.getElementById("mobileDrawerBackdrop");
    const closeButton = document.getElementById("mobileDrawerClose");

    // Pastikan semua elemen tersedia
    if (!toggle || !drawer || !backdrop || !closeButton) {
        return;
    }

    // Membuka menu
    const openDrawer = () => {

        drawer.classList.add("is-open");
        backdrop.classList.add("is-open");

        drawer.setAttribute("aria-hidden", "false");
        backdrop.setAttribute("aria-hidden", "false");

        toggle.setAttribute("aria-expanded", "true");

        document.body.classList.add("mobile-menu-open");

        closeButton.focus();
    };


    // Menutup menu
    const closeDrawer = () => {

        drawer.classList.remove("is-open");
        backdrop.classList.remove("is-open");

        drawer.setAttribute("aria-hidden", "true");
        backdrop.setAttribute("aria-hidden", "true");

        toggle.setAttribute("aria-expanded", "false");

        document.body.classList.remove("mobile-menu-open");

        toggle.focus();
    };


    // Tombol hamburger
    toggle.addEventListener("click", () => {

        const isOpen =
            toggle.getAttribute("aria-expanded") === "true";

        if (isOpen) {
            closeDrawer();
        } else {
            openDrawer();
        }

    });


    // Tombol silang
    closeButton.addEventListener("click", closeDrawer);


    // Klik area luar drawer
    backdrop.addEventListener("click", closeDrawer);


    // Tutup dengan tombol Escape
    document.addEventListener("keydown", (event) => {

        if (
            event.key === "Escape" &&
            drawer.classList.contains("is-open")
        ) {
            closeDrawer();
        }

    });


    // Tutup drawer setelah memilih menu
    drawer.querySelectorAll("a").forEach((link) => {

        link.addEventListener("click", closeDrawer);

    });


    // Tutup drawer ketika ukuran layar kembali desktop
    window.addEventListener("resize", () => {

        if (
            window.innerWidth > 820 &&
            drawer.classList.contains("is-open")
        ) {
            closeDrawer();
        }

    });

})();