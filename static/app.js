const menu=document.querySelector('[data-menu-button]'),nav=document.querySelector('[data-nav]');if(menu&&nav)menu.addEventListener('click',()=>{const open=nav.classList.toggle('is-open');menu.setAttribute('aria-expanded',String(open));});

