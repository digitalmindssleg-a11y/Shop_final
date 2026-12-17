(function ($) {
  "use strict";

  var windowOn = $(window);

  /* === Data Background Set === */
  $("[data-background]").each(function () {
    $(this).css(
      "background-image",
      "url( " + $(this).attr("data-background") + "  )"
    );
  });

  if ($("[data-bg-src]").length > 0) {
    $("[data-bg-src]").each(function () {
      var src = $(this).attr("data-bg-src");
      $(this).css("background-image", "url(" + src + ")");
      $(this).removeAttr("data-bg-src").addClass("background-image");
    });
  }

  if ($("[data-mask-src]").length > 0) {
    $("[data-mask-src]").each(function () {
      var mask = $(this).attr("data-mask-src");
      $(this).css({
        "mask-image": "url(" + mask + ")",
        "-webkit-mask-image": "url(" + mask + ")",
      });
      $(this).addClass("bg-mask");
      $(this).removeAttr("data-mask-src");
    });
  }

  /* === Sticky Header === */
  function pinned_header() {
    var lastScrollTop = 0;
    windowOn.on('scroll', function () {
      var currentScrollTop = $(this).scrollTop();
      if (currentScrollTop > lastScrollTop) {
        $('.header-sticky').removeClass('sticky');
        $('.header-sticky').addClass('transformed');
      } else if ($(this).scrollTop() <= 500) {
        $('.header-sticky').removeClass('sticky');
        $('.header-sticky').removeClass('transformed');
      } else {
        $('.header-sticky').addClass('sticky');
        $('.header-sticky').removeClass('transformed');
      }
      lastScrollTop = currentScrollTop;
    });
  }
  pinned_header();

  /* === Smooth Anchor Scroll === */
  document.querySelectorAll('a[href^="#"]:not(.mean-expand)').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault();
      const targetId = this.getAttribute('href').substring(1);
      const targetElement = document.getElementById(targetId);
      if (targetElement) {
        window.scrollTo({
          top: targetElement.offsetTop,
          behavior: 'smooth',
        });
      }
    });
  });

  // Custom Dropdown
  $(document).on('click', '.rr-dropdown', function (e) {
    $('.rr-dropdown').not(this).removeClass('is-open');
    $(this).toggleClass('is-open');
    e.stopPropagation();
  });

  $(document).on('click', '.rr-dropdown-item', function (e) {
    var $dropdown = $(this).closest('.rr-dropdown');
    var text = $(this).text();
    var value = $(this).data('value');

    $dropdown.find('.rr-dropdown-current').text(text);
    $dropdown.find('.rr-dropdown-item').removeClass('is-selected');
    $(this).addClass('is-selected');

    $dropdown.trigger('change', [value, text]);
  });

  $(document).on('click', function () {
    $('.rr-dropdown').removeClass('is-open');
  });

  /* === Swiper Initializations === */
  var hasSwiper = typeof Swiper !== "undefined";
  if (hasSwiper) {


    // Blog Sliders
    new Swiper(".blog-slider1", {
      spaceBetween: 30,
      speed: 1300,
      loop: true,
      centeredSlides: true,
      autoplay: { delay: 2000, disableOnInteraction: false },
      breakpoints: {
        0: { slidesPerView: 1 },
        768: { slidesPerView: 2 },
        1200: { slidesPerView: 3 }
      },
      navigation: { nextEl: ".blog-area4-wrapper-controls__arrowRight", prevEl: ".blog-area4-wrapper-controls__arrowLeft" },
    });

    // Brand Sliders
    new Swiper(".brand-slider", {
      spaceBetween: 30,
      speed: 1300,
      loop: true,
      autoplay: { delay: 2000 },
      breakpoints: {
        0: { slidesPerView: 2 },
        575: { slidesPerView: 3 },
        991: { slidesPerView: 4 },
        1200: { slidesPerView: 6 }
      },
    });

    // Category Sliders (Home 2 – Featured Categories)
    new Swiper(".featured-categorie2-slider", {
      spaceBetween: 20,
      speed: 900,
      loop: true,
      autoplay: { delay: 3000, disableOnInteraction: false },
      breakpoints: {
        0: { slidesPerView: 1 },
        575: { slidesPerView: 2 },
        992: { slidesPerView: 3 },
        1200: { slidesPerView: 3 }
      },
      navigation: { nextEl: ".featured-categorie2-controls__arrowRight", prevEl: ".featured-categorie2-controls__arrowLeft" },
      pagination: { el: ".featured-categorie2-pagination", clickable: true },
    });

    // Popular Categories Slider (Home 2)
    if (document.querySelector(".popular-categories-slider")) {
      new Swiper(".popular-categories-slider", {
        spaceBetween: 24,
        speed: 900,
        loop: true,
        autoplay: { delay: 3200, disableOnInteraction: false },
        breakpoints: {
          0:    { slidesPerView: 1 },
          575:  { slidesPerView: 2 },
          768:  { slidesPerView: 3 },
          992:  { slidesPerView: 4 },
          1200: { slidesPerView: 5 }
        },
        navigation: {
          nextEl: ".popular-categories__controls-arrowRight",
          prevEl: ".popular-categories__controls-arrowLeft"
        },
      });
    }


    // Trending Products Slider (Home 2 – Modern Redesign)
    if (document.querySelector(".trending-product-slider2")) {
      new Swiper(".trending-product-slider2", {
        spaceBetween: 24,
        speed: 900,
        loop: true,
        autoplay: { delay: 3200, disableOnInteraction: false },
        breakpoints: {
          0:    { slidesPerView: 1 },
          575:  { slidesPerView: 2 },
          768:  { slidesPerView: 2 },
          992:  { slidesPerView: 3 },
          1200: { slidesPerView: 4 }
        },
        navigation: {
          nextEl: ".trending-product2-controls__arrowRight",
          prevEl: ".trending-product2-controls__arrowLeft"
        },
      });
    }

    // Feedback 2 Testimonials Slider
    if (document.querySelector(".feedback2-slider")) {
      new Swiper(".feedback2-slider", {
        spaceBetween: 24,
        speed: 1000,
        loop: true,
        autoplay: { delay: 4000, disableOnInteraction: false },
        breakpoints: {
          0:    { slidesPerView: 1 },
          768:  { slidesPerView: 2 },
          1200: { slidesPerView: 3 }
        },
        navigation: {
          nextEl: ".feedback2-controls__arrowRight",
          prevEl: ".feedback2-controls__arrowLeft"
        },
      });
    }

    // Home 5: Featured Tech Gadgets Slider
    if (document.querySelector(".featured-tech-slider")) {
      new Swiper(".featured-tech-slider", {
        spaceBetween: 24,
        speed: 900,
        loop: true,
        autoplay: { delay: 3000, disableOnInteraction: false },
        breakpoints: {
          0:    { slidesPerView: 1 },
          575:  { slidesPerView: 2 },
          768:  { slidesPerView: 2 },
          992:  { slidesPerView: 3 },
          1200: { slidesPerView: 4 }
        },
      });
    }

    // Home 5: Cyber Testimonials Slider
    if (document.querySelector(".testimonials-slider")) {
      new Swiper(".testimonials-slider", {
        spaceBetween: 24,
        speed: 1000,
        loop: true,
        autoplay: { delay: 4000, disableOnInteraction: false },
        breakpoints: {
          0:    { slidesPerView: 1 },
          768:  { slidesPerView: 2 },
          1200: { slidesPerView: 2 }
        },
      });
    }

    // Home 5: Brand Showroom Slider
    if (document.querySelector(".showroom-slider")) {
      new Swiper(".showroom-slider", {
        spaceBetween: 24,
        speed: 900,
        loop: true,
        autoplay: { delay: 2500, disableOnInteraction: false },
        breakpoints: {
          0:    { slidesPerView: 2 },
          575:  { slidesPerView: 3 },
          768:  { slidesPerView: 4 },
          992:  { slidesPerView: 5 },
          1200: { slidesPerView: 6 }
        },
      });
    }
    // Testimonial Sliders
    var swiper = new Swiper(".testimonial3-slider", {
      loop: true,
      slidesPerView: 1,
      spaceBetween: 20,
      autoplay: {
        delay: 3000,
        disableOnInteraction: false,
      },
      breakpoints: {
        320: {
          slidesPerView: 1,
          spaceBetween: 10,
        },
        640: {
          slidesPerView: 2,
          spaceBetween: 10,
        },
        768: {
          slidesPerView: 2,
          spaceBetween: 10,
        },
        1024: {
          slidesPerView: 3,
          spaceBetween: 20,
        },
        1200: {
          slidesPerView: 5,
          spaceBetween: 20,
        },
      },
      navigation: {
        nextEl: ".testimonial3-controls__arrowLeft",
        prevEl: ".testimonial3-controls__arrowRight",
      },
    });

    if (document.querySelector(".testimonial-area8__active")) {
      new Swiper(".testimonial-area8__active", {
        loop: true,
        speed: 800,
        spaceBetween: 20,
        autoplay: { delay: 3000 },
        breakpoints: {
          0: { slidesPerView: 1 },
          768: { slidesPerView: 2 }
        },
      });
    }

    // Index3 Featured Product Slider
    if (document.querySelector(".featured-product3-slider")) {
      new Swiper(".featured-product3-slider", {
        spaceBetween: 24,
        speed: 1000,
        loop: true,
        autoplay: { delay: 3000, disableOnInteraction: false },
        breakpoints: {
          0: { slidesPerView: 1 },
          768: { slidesPerView: 2 },
          1200: { slidesPerView: 2 }
        },
        navigation: {
          nextEl: ".featured-product-controls__arrowRight",
          prevEl: ".featured-product-controls__arrowLeft"
        },
      });
    }


    // Related Product Slider (Shop Details 1)
    if (document.querySelector(".shop-product-slide")) {
      new Swiper(".shop-product-slide", {
        spaceBetween: 24,
        speed: 1000,
        loop: true,
        autoplay: { delay: 3000, disableOnInteraction: false },
        breakpoints: {
          0: { slidesPerView: 1 },
          575: { slidesPerView: 2 },
          768: { slidesPerView: 2 },
          992: { slidesPerView: 3 },
          1200: { slidesPerView: 4 }
        }
      });
    }


    // Instagram Slider
    if ($('.instagram-slider').length > 0) {
      const InstagramSlider = new Swiper(".instagram-slider", {
        spaceBetween: 30,
        speed: 1300,
        loop: true,
        centeredSlides: true,
        autoplay: {
          delay: 2000,
          disableOnInteraction: false,
        },

        breakpoints: {
          1199: {
            slidesPerView: 5,
          },
          991: {
            slidesPerView: 4,
          },
          767: {
            slidesPerView: 3,
          },
          575: {
            slidesPerView: 2,
          },
          0: {
            slidesPerView: 1,
          },
        },
      });
    }
  }

  /* === Quantity Controls === */
  (function initQuantityControls() {
    var qtyInput = document.getElementById("quantity");
    var inc = document.getElementById("increase");
    var dec = document.getElementById("decrease");
    if (!qtyInput) return;
    if (!qtyInput.value) qtyInput.value = "1";
    if (inc) {
      inc.addEventListener("click", function () {
        var v = parseInt(qtyInput.value || "0", 10) || 0;
        qtyInput.value = v + 1;
        qtyInput.dispatchEvent(new Event("input"));
      });
    }
    if (dec) {
      dec.addEventListener("click", function () {
        var v = parseInt(qtyInput.value || "0", 10) || 0;
        if (v > 1) {
          qtyInput.value = v - 1;
          qtyInput.dispatchEvent(new Event("input"));
        }
      });
    }
  })();

  /* === Cart Logic === */
  var $cartBody = $(".cart-page__body");
  if ($cartBody.length) {
    var SHIPPING = 8.0;
    function money(n) { return "$" + (Number(n) || 0).toFixed(2); }
    function recalcAll() {
      var subtotal = 0;
      $cartBody.find(".cart-page__item").each(function () {
        var $row = $(this);
        var unit = parseFloat(String($row.data("unit-price")).replace(/,/g, "")) || 0;
        var qty = parseInt($row.find(".cart-page__qty-input").val(), 10) || 1;
        var total = unit * qty;
        $row.find(".cart-page__total").text(money(total));
        subtotal += total;
      });
      $("#cart-subtotal").text(money(subtotal));
      $("#cart-shipping").text(money(subtotal > 0 ? SHIPPING : 0));
      $("#cart-total").text(money(subtotal + (subtotal > 0 ? SHIPPING : 0)));
    }

    $cartBody.on("click", ".cart-page__qty-btn--minus", function () {
      var $input = $(this).closest(".cart-page__item").find(".cart-page__qty-input");
      $input.val(Math.max(1, parseInt($input.val()) - 1)).trigger("input");
      recalcAll();
    });
    $cartBody.on("click", ".cart-page__qty-btn--plus", function () {
      var $input = $(this).closest(".cart-page__item").find(".cart-page__qty-input");
      $input.val(parseInt($input.val()) + 1).trigger("input");
      recalcAll();
    });
    $cartBody.on("click", ".cart-page__remove", function () {
      $(this).closest(".cart-page__item").remove();
      recalcAll();
    });
    $cartBody.on("input", ".cart-page__qty-input", function () {
      if (parseInt($(this).val()) < 1) $(this).val(1);
      recalcAll();
    });
    recalcAll();
  }

  /* === Countdown === */
  const targetDate = new Date("2026-12-31 00:00:00").getTime();
  function updateCountdown() {
    const now = new Date().getTime();
    const distance = targetDate - now;
    if (distance < 0) return;
    const days = Math.floor(distance / (1000 * 60 * 60 * 24));
    const hours = Math.floor((distance / (1000 * 60 * 60)) % 24);
    const minutes = Math.floor((distance / (1000 * 60)) % 60);
    const seconds = Math.floor((distance / 1000) % 60);
    if (document.getElementById("days")) document.getElementById("days").innerText = days.toString().padStart(2, "0");
    if (document.getElementById("hours")) document.getElementById("hours").innerText = hours.toString().padStart(2, "0");
    if (document.getElementById("minutes")) document.getElementById("minutes").innerText = minutes.toString().padStart(2, "0");
    if (document.getElementById("seconds")) document.getElementById("seconds").innerText = seconds.toString().padStart(2, "0");
  }
  if (document.getElementById("days")) {
    setInterval(updateCountdown, 1000);
    updateCountdown();
  }
  /* === Search Popup Toggle === */
  $(document).on("click", ".search-trigger-btn", function (e) {
    e.preventDefault();
    $("#search-popup").addClass("active");
    setTimeout(function() {
      $("#search-popup").find("input").focus();
    }, 300);
  });

  $(document).on("click", ".search-popup__close, .search-popup", function (e) {
    if ($(e.target).closest(".search-popup__content").length === 0 || $(e.target).hasClass("search-popup__close") || $(e.target).closest(".search-popup__close").length) {
      $("#search-popup").removeClass("active");
    }
  });

  $(document).on("keydown", function (e) {
    if (e.key === "Escape") {
      $("#search-popup").removeClass("active");
    }
  });

})(jQuery);
