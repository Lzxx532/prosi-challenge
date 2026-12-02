'use strict';
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#navigation');
menu.addEventListener('click', () => {
  const open = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
});
nav.addEventListener('click', event => {
  if (event.target.closest('a')) {
    menu.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
  }
});
const tabs = [...document.querySelectorAll('[data-tab]')];
function selectExample(level, focus = false) {
  if (!tabs.some(tab => tab.dataset.tab === level)) return;
  document.querySelectorAll('audio').forEach(player => player.pause());
  tabs.forEach(tab => {
    const selected = tab.dataset.tab === level;
    tab.setAttribute('aria-selected', String(selected));
    tab.tabIndex = selected ? 0 : -1;
    document.getElementById(tab.getAttribute('aria-controls')).hidden = !selected;
    if (selected && focus) tab.focus();
  });
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => selectExample(tab.dataset.tab));
  tab.addEventListener('keydown', event => {
    let target;
    if (event.key === 'ArrowRight') target = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') target = (index + tabs.length - 1) % tabs.length;
    if (event.key === 'Home') target = 0;
    if (event.key === 'End') target = tabs.length - 1;
    if (target !== undefined) {
      event.preventDefault();
      selectExample(tabs[target].dataset.tab, true);
    }
  });
});
document.querySelectorAll('[data-example]').forEach(link => {
  link.addEventListener('click', () => selectExample(link.dataset.example));
});
document.querySelectorAll('audio').forEach(player => {
  player.addEventListener('play', () => {
    document.querySelectorAll('audio').forEach(other => {
      if (other !== player) other.pause();
    });
  });
});
document.querySelectorAll('[data-seek]').forEach(button => {
  button.addEventListener('click', async () => {
    const player = document.getElementById(button.dataset.player);
    player.currentTime = Number(button.dataset.seek);
    try {
      await player.play();
    } catch {
      button.textContent = 'Use the player above to start playback';
    }
  });
});
document.querySelectorAll('.bc-playback').forEach(timeline => {
  const player = document.getElementById(timeline.dataset.player);
  const label = timeline.querySelector('.playback-state');
  const progress = timeline.querySelector('.playback-progress');
  const update = () => {
    const time = player.currentTime;
    const active = time >= Number(timeline.dataset.windowStart) && time < Number(timeline.dataset.windowEnd);
    const state = active ? 'Backchannel opportunity' : time >= Number(timeline.dataset.windowEnd) ? 'User continues' : 'User speaking';
    if (label.textContent !== state) label.textContent = state;
    timeline.classList.toggle('bc-active', active);
    progress.style.width = `${Number.isFinite(player.duration) ? time / player.duration * 100 : 0}%`;
  };
  player.addEventListener('timeupdate', update);
  player.addEventListener('seeked', update);
});
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      nav.querySelectorAll('a').forEach(a => a.classList.toggle('active', a.hash === `#${entry.target.id}`));
    });
  }, {rootMargin:'-15% 0px -65% 0px', threshold:0});
  document.querySelectorAll('main > section[id]').forEach(section => observer.observe(section));
}
