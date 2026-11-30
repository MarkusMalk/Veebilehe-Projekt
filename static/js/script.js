// Leiame veebilehelt kõik nupud, millega saab filtreid avada ja sulgeda. (class= collapsible)
const collapsibles = document.querySelectorAll(".collapsible");

// Käime kõik leitud filtrinupud ükshaaval läbi.
collapsibles.forEach(button => {
    // Määrame, et filtri nupule vajutamisel käivitatakse järgnev tegevus.
    button.addEventListener("click", function () {
        // Leiame filtri sisu, mis asub nupu all.
        const content = this.nextElementSibling;

        // Kontrollime, kas filtri sisu on avatud. Kui jah, siis peidame
        if (content.style.display === "block") {
            content.style.display = "none";

        } else {
            // Kui filter on suletud, avame selle.
            content.style.display = "block";
        }
    });
});
