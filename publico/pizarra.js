// Abre cada post-it en un modal. Sin JavaScript, el enlace lleva a la página de la nota.

document.addEventListener("click", (evento) => {
  const enlace = evento.target.closest("a[data-modal]");
  const conTecla = evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey;
  if (enlace && evento.button === 0 && !conTecla) {
    const modal = document.getElementById(enlace.dataset.modal);
    if (modal && typeof modal.showModal === "function") {
      evento.preventDefault();
      modal.showModal();
    }
    return;
  }

  if (evento.target.closest("[data-cerrar]")) {
    evento.target.closest("dialog").close();
    return;
  }

  // Un clic en el fondo oscuro, fuera del papel, también cierra.
  if (evento.target instanceof HTMLDialogElement) {
    const caja = evento.target.getBoundingClientRect();
    const fuera =
      evento.clientX < caja.left || evento.clientX > caja.right ||
      evento.clientY < caja.top || evento.clientY > caja.bottom;
    if (fuera) evento.target.close();
  }
});

document.addEventListener("submit", (evento) => {
  const pregunta = evento.target.dataset.confirmar;
  if (pregunta && !window.confirm(pregunta)) evento.preventDefault();
});
