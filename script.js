// Search functionality

const searchButton = document.querySelector(".search-box button");
const searchInput = document.querySelector(".search-box input");

searchButton.addEventListener("click", function () {

    const searchValue = searchInput.value.trim();

    if (searchValue === "") {
        alert("Please enter a restaurant or food name!");
    } else {
        alert("You searched for: " + searchValue);
    }

});