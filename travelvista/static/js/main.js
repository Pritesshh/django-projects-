document.addEventListener('DOMContentLoaded', function () {
  const loader = document.getElementById('page-loader');
  if (loader) {
    setTimeout(function () {
      loader.style.opacity = '0';
      loader.style.visibility = 'hidden';
      setTimeout(function () {
        if (loader.parentNode) {
          loader.parentNode.removeChild(loader);
        }
      }, 300);
    }, 300);
  }

  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', function () {
      if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
      } else {
        navbar.classList.remove('scrolled');
      }
    });
  }

  const tabs = document.querySelectorAll('.search-tab');
  const typeInput = document.getElementById('transport-type');

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      tabs.forEach(function (t) {
        t.classList.remove('active');
      });
      tab.classList.add('active');
      if (typeInput) {
        typeInput.value = tab.dataset.type || 'ALL';
      }
    });
  });

  const messages = document.querySelectorAll('.message');
  messages.forEach(function (msg, index) {
    setTimeout(function () {
      msg.style.opacity = '0';
      msg.style.transform = 'translateX(20px)';
      setTimeout(function () {
        if (msg.parentNode) {
          msg.parentNode.removeChild(msg);
        }
      }, 300);
    }, 4000 + index * 500);
  });
});