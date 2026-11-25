const searchButton = document.getElementById("searchButton");
const searchInput = document.getElementById("searchInput");

searchButton.addEventListener("click", function () {

    const searchValue = searchInput.value.toLowerCase().trim();

    const cards = document.querySelectorAll(".searchable");

    cards.forEach(function (card) {

        const cardText = card.innerText.toLowerCase();

        if (cardText.includes(searchValue)) {
            card.style.display = "";
        } else {
            card.style.display = "none";
        }

    });

});