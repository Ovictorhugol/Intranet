const hero = document.querySelector(".hero");
const slides = [...hero.querySelectorAll(".slide")];
if (slides.length > 1) {
    let index = 0;
    const controls = hero.querySelector(".controles");
    const [previous, next] = controls.querySelectorAll("button");
    const position = controls.querySelector(".posicao");
    function show(target) {
        const hadFocus = slides[index].contains(document.activeElement);
        slides[index].hidden = true;
        index = (target + slides.length) % slides.length;
        slides[index].hidden = false;
        if (!controls.hidden) slides[index].classList.add("trocado");
        hero.dataset.slide = index;
        position.textContent = (index + 1) + " / " + slides.length;
        if (hadFocus) slides[index].querySelector("a").focus({preventScroll:true});
    }
    previous.onclick = () => show(index - 1);
    next.onclick = () => show(index + 1);
    hero.addEventListener("keydown", event => {
        if (event.altKey || event.ctrlKey || event.metaKey) return;
        if (event.key === "ArrowLeft") show(index - 1);
        if (event.key === "ArrowRight") show(index + 1);
    });
    let start;
    hero.addEventListener("touchstart", event => {
        start = event.touches.length === 1 ? event.touches[0] : null;
    }, {passive:true});
    hero.addEventListener("touchend", event => {
        if (!start) return;
        const end = event.changedTouches[0];
        const dx = end.clientX - start.clientX;
        const dy = end.clientY - start.clientY;
        start = null;
        if (Math.abs(dx) > Math.max(50, Math.abs(dy) * 1.5)) show(index + (dx < 0 ? 1 : -1));
    }, {passive:true});
    show(0);
    controls.hidden = false;
}
