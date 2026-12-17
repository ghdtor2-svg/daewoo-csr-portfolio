const viewer = document.querySelector('dialog');
document.querySelectorAll('button img').forEach(photo => {
  photo.parentElement.addEventListener('click', () => {
    const target = viewer.querySelector('img');
    target.src = photo.src;
    target.alt = photo.alt;
    viewer.querySelector('p').textContent = photo.alt;
    viewer.showModal();
  });
});
viewer.addEventListener('click', e => {
  if (e.target === viewer) viewer.close();
});
function reveal(hash) {
  const project = document.getElementById(hash.slice(1));
  if (project?.matches('.grid article')) {
    project.querySelector('details').open = true;
    project.scrollIntoView({block:'start'});
  }
}
window.addEventListener('hashchange', () => reveal(location.hash));
document.querySelectorAll('.metrics a').forEach(a => {
  a.addEventListener('click', () => reveal(a.hash));
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 110 80');
  svg.setAttribute('aria-hidden','true');
  for(let i=0;i<10;i++){
    const ring = document.createElementNS(svg.namespaceURI,'ellipse');
    for(const [k,v] of Object.entries({cx:30+i*5,cy:40,rx:22+i,ry:29,transform:'rotate(-22 55 40)'})) ring.setAttribute(k,v);
    svg.append(ring);
  }
  a.append(svg);
});
reveal(location.hash);
