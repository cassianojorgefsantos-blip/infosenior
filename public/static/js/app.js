const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

// ---------- Cabeçalho ganha fundo depois que a página rola ----------
const topbar = document.querySelector('[data-topbar]');
const onScroll = () => topbar.toggleAttribute('data-scrolled', window.scrollY > 8);
onScroll();
window.addEventListener('scroll', onScroll, { passive: true });

// ---------- Revelação ao rolar: uma vez só ----------
const revealer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.setAttribute('data-visible', '');
      revealer.unobserve(entry.target);
    });
  },
  { rootMargin: '0px 0px -10% 0px' }
);
document.querySelectorAll('[data-reveal]').forEach((el) => revealer.observe(el));

// ---------- Parallax leve no hero (só transform, um rAF por frame) ----------
const parallax = [...document.querySelectorAll('[data-parallax]')];
if (parallax.length && !reduceMotion) {
  let ticking = false;
  const update = () => {
    const y = window.scrollY;
    parallax.forEach((el) => {
      el.style.translate = `0 ${y * Number(el.dataset.parallax) * -1}px`;
    });
    ticking = false;
  };
  window.addEventListener('scroll', () => {
    if (!ticking) { requestAnimationFrame(update); ticking = true; }
  }, { passive: true });
}

// ---------- Luz que segue o mouse nos cards (atualiza só o próprio card) ----------
if (finePointer) {
  document.querySelectorAll('[data-spotlight]').forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--x', `${e.clientX - r.left}px`);
      card.style.setProperty('--y', `${e.clientY - r.top}px`);
    });
  });
}

// ---------- Menu da conta ----------
const trigger = document.querySelector('[data-account-trigger]');
const menu = document.querySelector('[data-account-menu]');

if (trigger && menu) {
  const setOpen = (open) => {
    menu.hidden = !open;
    trigger.setAttribute('aria-expanded', String(open));
  };
  trigger.addEventListener('click', (e) => {
    e.stopPropagation();
    setOpen(menu.hidden);
  });
  document.addEventListener('click', (e) => {
    if (!menu.hidden && !menu.contains(e.target)) setOpen(false);
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !menu.hidden) {
      setOpen(false);
      trigger.focus();
    }
  });
}

// ---------- Segurar para excluir (2s; mouse, toque ou Enter/Espaço) ----------
document.querySelectorAll('[data-hold]').forEach((button) => {
  const fill = button.querySelector('.hold__fill');
  const form = button.closest('form');
  const start = () => button.classList.add('is-holding');
  const cancel = () => button.classList.remove('is-holding');

  button.addEventListener('pointerdown', (e) => {
    button.setPointerCapture(e.pointerId);
    start();
  });
  button.addEventListener('pointerup', cancel);
  button.addEventListener('pointercancel', cancel);
  button.addEventListener('lostpointercapture', cancel);
  button.addEventListener('keydown', (e) => {
    if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) {
      e.preventDefault();
      start();
    }
  });
  button.addEventListener('keyup', (e) => {
    if (e.key === 'Enter' || e.key === ' ') cancel();
  });
  fill.addEventListener('transitionend', (e) => {
    if (e.propertyName === 'clip-path' && button.classList.contains('is-holding')) form.submit();
  });
});

// Lê um tempo do :root (tokens transitions.dev) para o JS andar junto com o CSS.
const rootCss = getComputedStyle(document.documentElement);
const ms = (name, fallback) => {
  const v = parseFloat(rootCss.getPropertyValue(name));
  return Number.isFinite(v) ? v : fallback;
};

// ---------- Tamanho da letra: A− / A+ (guarda a escolha) ----------
const FS_MAX = 2;
const fsButtons = document.querySelectorAll('[data-fs-step]');
const getFs = () => Number(document.documentElement.dataset.fs || 0);
const syncFs = () => {
  const fs = getFs();
  fsButtons.forEach((b) => {
    const step = Number(b.dataset.fsStep);
    b.disabled = (step < 0 && fs <= 0) || (step > 0 && fs >= FS_MAX);
  });
};
fsButtons.forEach((b) => {
  b.addEventListener('click', () => {
    const fs = Math.min(FS_MAX, Math.max(0, getFs() + Number(b.dataset.fsStep)));
    if (fs) document.documentElement.dataset.fs = String(fs);
    else delete document.documentElement.dataset.fs;
    try { localStorage.setItem('infosenior-letra', String(fs)); } catch (e) {}
    syncFs();
  });
});
syncFs();

// ---------- Menu do celular (transitions.dev · menu dropdown) ----------
const menuToggle = document.querySelector('[data-menu-toggle]');
const mobileMenu = document.querySelector('[data-menu]');
if (menuToggle && mobileMenu) {
  let closeTimer;
  const isOpen = () => menuToggle.getAttribute('aria-expanded') === 'true';
  const openMenu = () => {
    clearTimeout(closeTimer);
    mobileMenu.hidden = false;
    mobileMenu.classList.remove('is-closing');
    void mobileMenu.offsetWidth; // parte da escala de repouso
    mobileMenu.classList.add('is-open');
    menuToggle.setAttribute('aria-expanded', 'true');
  };
  const closeMenu = (focusBack) => {
    mobileMenu.classList.remove('is-open');
    mobileMenu.classList.add('is-closing');
    menuToggle.setAttribute('aria-expanded', 'false');
    closeTimer = setTimeout(() => {
      mobileMenu.classList.remove('is-closing');
      mobileMenu.hidden = true;
    }, ms('--dropdown-close-dur', 150));
    if (focusBack) menuToggle.focus();
  };
  menuToggle.addEventListener('click', (e) => {
    e.stopPropagation();
    isOpen() ? closeMenu() : openMenu();
  });
  document.addEventListener('click', (e) => {
    if (isOpen() && !mobileMenu.contains(e.target)) closeMenu();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && isOpen()) closeMenu(true);
  });
  mobileMenu.addEventListener('click', (e) => {
    if (e.target.closest('a')) closeMenu();
  });
  window.matchMedia('(min-width: 1081px)').addEventListener('change', (e) => {
    if (e.matches && isOpen()) closeMenu();
  });
}

// ---------- Mostrar / esconder a senha ----------
document.querySelectorAll('[data-reveal-password]').forEach((btn) => {
  const input = document.getElementById(btn.getAttribute('aria-controls'));
  btn.addEventListener('click', () => {
    const show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    btn.textContent = show ? 'Esconder' : 'Mostrar';
    btn.setAttribute('aria-pressed', String(show));
    input.focus();
  });
});

// ---------- Erro no campo (transitions.dev · error state shake) ----------
// Sem volta automática: o público lê com calma, então o erro só some quando a pessoa digita.
const shake = (wrap) => {
  const box = wrap.querySelector('.t-input');
  wrap.classList.add('is-error');
  box.classList.add('is-error');
  box.classList.remove('is-shaking');
  void box.offsetWidth; // reinicia o balanço
  box.classList.add('is-shaking');
  const shakeMs = ms('--shake-dur-a', 80) * 2 + ms('--shake-dur-b', 60) * 2;
  setTimeout(() => box.classList.remove('is-shaking'), shakeMs + 20);
};

const clearError = (wrap) => {
  const input = wrap.querySelector('input');
  wrap.classList.remove('is-error');
  wrap.querySelector('.t-input').classList.remove('is-error');
  input.removeAttribute('aria-invalid');
};

const showError = (wrap, message) => {
  const input = wrap.querySelector('input');
  const msg = wrap.querySelector('.t-error-msg');
  msg.textContent = message;
  input.setAttribute('aria-invalid', 'true');
  input.setAttribute('aria-describedby', msg.id);
  shake(wrap);
};

document.querySelectorAll('[data-field]').forEach((wrap) => {
  // Erro vindo do servidor: balança assim que a página abre.
  if (wrap.classList.contains('is-error')) requestAnimationFrame(() => shake(wrap));
  wrap.querySelector('input').addEventListener('input', () => clearError(wrap));
});

const messageFor = (input) => {
  const v = input.validity;
  if (v.valueMissing) return input.type === 'password' ? 'Escreva a senha.' : 'Escreva o nome de usuário.';
  if (v.tooShort) return `Use pelo menos ${input.minLength} caracteres.`;
  return input.validationMessage;
};

document.querySelectorAll('form[data-form]').forEach((form) => {
  form.addEventListener('submit', (e) => {
    let first = null;
    form.querySelectorAll('[data-field]').forEach((wrap) => {
      const input = wrap.querySelector('input');
      if (input.type === 'text') input.value = input.value.trim();
      if (!input.checkValidity()) {
        showError(wrap, messageFor(input));
        first = first || input;
      }
    });
    if (first) {
      e.preventDefault();
      first.focus();
      return;
    }
    // Enviando: troca o texto e evita clique duplo.
    const btn = form.querySelector('[data-submit]');
    if (btn) {
      btn.classList.add('is-sending');
      btn.setAttribute('aria-disabled', 'true');
      const label = btn.querySelector('.btn__label');
      btn.dataset.label = label.textContent;
      label.textContent = btn.dataset.sending;
    }
  });
});

// Voltar pelo histórico mostra a página do cache: destrava o botão.
window.addEventListener('pageshow', (e) => {
  if (!e.persisted) return;
  document.querySelectorAll('[data-submit].is-sending').forEach((btn) => {
    btn.classList.remove('is-sending');
    btn.removeAttribute('aria-disabled');
    btn.querySelector('.btn__label').textContent = btn.dataset.label;
  });
});

// ---------- Avisos (transitions.dev · toast) ----------
document.querySelectorAll('[data-toast]').forEach((toast, i) => {
  const close = () => {
    toast.classList.remove('is-open');
    setTimeout(() => toast.remove(), ms('--toast-close', 250) + 30);
  };
  setTimeout(() => toast.classList.add('is-open'), 250 + i * 120);
  let timer = setTimeout(close, 6000 + i * 120);
  toast.addEventListener('pointerenter', () => clearTimeout(timer));
  toast.addEventListener('pointerleave', () => { timer = setTimeout(close, 2500); });
  toast.querySelector('[data-toast-close]').addEventListener('click', close);
});
