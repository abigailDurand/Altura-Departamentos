'use strict';
const $ = selector => document.querySelector(selector);
const paths = {
  heart:'M12 21 3 12C-3 5 6 0 12 7 18 0 27 5 21 12Z',
  pin:'M12 22S4 14 4 9A8 8 0 0 1 20 9Q20 14 12 22ZM15 9a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  map:'M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3zM9 2v17M15 5v17',
  tower:'M3 21h18M5 21V3h10v18M15 9h5v12M8 7h1m2 0h1M8 11h1m2 0h1M8 15h1m2 0h1',
  bed:'M2 20V6m0 8h20v6m0-3H2m4-3V9h5v5m0-5h7q4 0 4 5',
  bath:'M2 12h20l-2 5q-1 2-4 2H8q-3 0-4-2zM5 12V6a3 3 0 0 1 6 0M9 7h4M7 19l-1 2m11-2 1 2',
  tag:'M2 3h10l10 10-9 9L2 11ZM9 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0',
  reset:'M3 4v6h6M3 10a9 9 0 1 1 1 7',
  sort:'M7 20V4l-4 4m4-4 4 4M17 4v16l-4-4m4 4 4-4',
  area:'M3 9V3h6m6 0h6v6m0 6v6h-6M9 21H3v-6M8 16l8-8m-5 0h5v5',
  close:'M5 5l14 14M5 19 19 5'
};
const icon = key => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="${paths[key]}"/></svg>`;
document.querySelectorAll('[data-icon]').forEach(el => el.innerHTML = icon(el.dataset.icon));
const price = u => `S/ ${u.price.toLocaleString('en-US')}`;
const title = u => `${u.building.name} · Dpto. ${u.number}`;
const point = b => `${b.lat}, ${b.lon}`;
const mapLink = b => `<a target="_blank" rel="noopener noreferrer" href="https://www.openstreetmap.org/?mlat=${b.lat}&amp;mlon=${b.lon}#map=17/${b.lat}/${b.lon}">Abrir en OpenStreetMap ↗</a>`;
const photo = u => `<div class="photo p${u.photo}" role="img" aria-label="${u.feature}"></div>`;
const stats = u => `<div class="stats"><span>${icon('area')}${u.area} m²</span>
  <span>${icon('bed')}${u.beds} dorm.</span><span>${icon('bath')}${u.baths} baño${u.baths > 1 ? 's' : ''}</span></div>`;
const press = (id, active) => $(id).setAttribute('aria-pressed', String(active));
let units = [], savedOnly = false, showMap = false, selected;
let saved = new Set();
try { saved = new Set(JSON.parse(localStorage.getItem('altura-v1') || '[]')); } catch {}

function card(u) {
  return `<article>${photo(u)}
    <span class="badge ${u.available ? '' : 'held'}">${u.available ? 'Disponible' : 'Reservado'}</span>
    <button class="heart" data-save="${u.id}" aria-pressed="${saved.has(u.id)}" aria-label="Guardar ${title(u)}">${icon('heart')}</button>
    <div class="info"><strong>${price(u)}</strong>
    <h2><button data-open="${u.id}">${title(u)}</button></h2>
    <p>${icon('pin')}${u.building.address} · Piso ${u.floor}</p>${stats(u)}</div></article>`;
}

function renderMap(list) {
  const buildings = [...new Set(list.map(u => u.building))];
  const b = selected = buildings.includes(selected) ? selected : buildings[0];
  const box = [b.lon-.006,b.lat-.004,b.lon+.006,b.lat+.004].join(',');
  $('#location').innerHTML = `<div>${buildings.map((v,i) =>
    `<button data-place="${i}" aria-pressed="${v===b}"><b>${v.name}</b>${v.address} · ${point(v)}</button>`
  ).join('')}${mapLink(b)}</div>
  <iframe title="Mapa de ${b.name}" referrerpolicy="no-referrer" src="https://www.openstreetmap.org/export/embed.html?bbox=${box}&amp;layer=mapnik&amp;marker=${b.lat},${b.lon}"></iframe>`;
  $('#location').querySelectorAll('button').forEach(button => button.onclick = () => {
    selected = buildings[button.dataset.place];
    render();
  });
  return list.filter(u => u.building === selected);
}

function render() {
  press('#all', !savedOnly);
  press('#favorites', savedOnly);
  press('#grid', !showMap);
  press('#map', showMap);
  $('#total').textContent = saved.size;
  const building = $('#building').value, beds = +$('#beds').value, limit = +$('#price').value;
  let list = units.filter(u => (!savedOnly || saved.has(u.id)) &&
    (!building || u.building.name === building) && (!beds || u.beds === beds) && (!limit || u.price <= limit));
  const order = $('#sort').value;
  if (order) list.sort((a,b) => order === 'area' ? b.area - a.area :
    (a.price - b.price) * (order === 'low' ? 1 : -1));
  $('#location').hidden = !showMap || list.length === 0;
  if (!$('#location').hidden) list = renderMap(list);
  else $('#location').replaceChildren();
  $('#count').textContent = `${list.length} departamento${list.length === 1 ? '' : 's'}`;
  $('#empty').hidden = list.length > 0;
  $('#cards').innerHTML = list.map(card).join('');
}

function details(u) {
  const b = u.building;
  $('#detail').innerHTML = `${photo(u)}<div class="info">
    <strong>${price(u)}</strong><h2 id="title">${title(u)}</h2>
    <p>${u.feature} · Piso ${u.floor} de ${b.floors}</p>${stats(u)}
    <p>${icon('tower')}${b.amenities}</p>
    <p>${icon('pin')}${b.address}, Tingo María · ${point(b)}</p>${mapLink(b)}
    ${u.available ? `<button id="request" class="primary">Solicitar visita</button>
      <form hidden id="visit"><h3>Coordinar una visita</h3>
        <label>Nombre<input required name="name" autocomplete="name" minlength="2" maxlength="80"></label>
        <label>Correo electrónico<input type="email" required name="email" autocomplete="email" maxlength="254"></label>
        <p>Demo local. Usa datos ficticios. La solicitud se guarda en este equipo.</p>
        <button class="primary">Enviar solicitud</button>
      </form><p role="status" id="status"></p>` : '<p>Departamento reservado. Las visitas están cerradas.</p>'}</div>`;
  if (u.available) {
    const form = $('#visit'), status = $('#status');
    $('#request').onclick = event => {
      event.target.hidden = true;
      form.hidden = false;
      form.elements.name.focus();
      form.scrollIntoView({block:'nearest'});
    };
    form.onsubmit = async event => {
      event.preventDefault();
      const button = form.querySelector('button');
      button.disabled = true;
      try {
        const res = await fetch('/api/visits', {method:'POST', headers:{'Content-Type':'application/json'},
          body:JSON.stringify({...Object.fromEntries(new FormData(form)), unit:u.id})});
        if (res.ok) {
          form.hidden = true;
          status.textContent = 'Solicitud registrada. La fecha de visita queda pendiente de confirmación.';
        } else status.textContent = res.status === 422 ? 'Revisa el nombre y el correo.' : 'No se pudo registrar la visita. Actualiza la página.';
      } catch { status.textContent = 'Sin conexión. Inténtalo de nuevo.'; }
      finally { button.disabled = false; status.scrollIntoView({block:'nearest'}); }
    };
  }
  $('dialog').showModal();
  $('dialog').scrollTop = 0;
}

$('#close').onclick = () => $('dialog').close();
$('#cards').onclick = event => {
  const button = event.target.closest('button');
  if (!button) return;
  const id = button.dataset.save;
  if (!id) return details(units.find(u => u.id === button.dataset.open));
  if (saved.has(id)) saved.delete(id); else saved.add(id);
  try { localStorage.setItem('altura-v1',JSON.stringify([...saved])); } catch {}
  render();
  document.querySelector(`[data-save="${id}"]`)?.focus({preventScroll:true});
};
$('#filters').onchange = $('#sort').onchange = render;
$('#clear').onclick = () => { $('#filters').reset(); render(); };
$('#reset').onclick = () => { savedOnly = showMap = false; $('#clear').click(); };
$('#favorites').onclick = () => { savedOnly = true; render(); };
$('#all').onclick = () => { savedOnly = false; render(); };
$('#grid').onclick = () => { showMap = false; render(); };
$('#map').onclick = () => { showMap = true; render(); };
fetch('/api/catalog').then(res => res.json()).then(buildings => {
  for (const building of buildings) {
    $('#building').add(new Option(building.name, building.name));
    units.push(...building.units.map(u => ({...u,building})));
  }
  units.sort((a,b) => a.photo - b.photo);
  saved = new Set(units.filter(u => saved.has(u.id)).map(u => u.id));
  render();
}).catch(() => { $('#count').textContent = 'No se pudo cargar el catálogo. Recarga la página.'; });
