
const API_URL = "/api/cars/";
const COMMONS_API = "https://commons.wikimedia.org/w/api.php";

const carsList = document.querySelector("#carsList");
const catalogMessage = document.querySelector("#catalogMessage");
const searchForm = document.querySelector("#searchForm");
const searchId = document.querySelector("#searchId");
const searchResult = document.querySelector("#searchResult");
const searchMessage = document.querySelector("#searchMessage");
const apiStatus = document.querySelector("#apiStatus");
const showAllButton = document.querySelector("#showAllButton");
const refreshButton = document.querySelector("#refreshButton");

const imageCache = new Map();
const usedImages = new Set();

let fallbackImages = [];
let fallbackIndex = 0;


// --------------------------------------------------
// Работа с API
// --------------------------------------------------

function getCookie(name) {
    const cookies = document.cookie.split(";");

    for (const cookie of cookies) {
        const [key, ...value] = cookie.trim().split("=");

        if (key === name) {
            return decodeURIComponent(value.join("="));
        }
    }

    return null;
}


async function apiRequest(url, options = {}) {
    const headers = {
        ...(options.headers || {}),
    };

    if (options.body) {
        headers["Content-Type"] = "application/json";
    }

    const csrfToken = getCookie("csrftoken");

    if (csrfToken) {
        headers["X-CSRFToken"] = csrfToken;
    }

    const response = await fetch(url, {
        ...options,
        headers,
    });

    if (response.status === 204) {
        return null;
    }

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        const errorMessage =
            data?.detail ||
            data?.message ||
            JSON.stringify(data) ||
            `Ошибка HTTP ${response.status}`;

        const error = new Error(errorMessage);
        error.status = response.status;

        throw error;
    }

    return data;
}


// --------------------------------------------------
// Поиск фотографий Wikimedia Commons
// --------------------------------------------------

async function searchCommonsImages(query, limit = 30) {
    if (imageCache.has(query)) {
        return imageCache.get(query);
    }

    const request = (async () => {
        const params = new URLSearchParams({
            action: "query",
            generator: "search",
            gsrsearch: query,
            gsrnamespace: "6",
            gsrlimit: String(limit),
            prop: "imageinfo",
            iiprop: "url",
            iiurlwidth: "700",
            format: "json",
            origin: "*",
        });

        const response = await fetch(
            `${COMMONS_API}?${params.toString()}`
        );

        if (!response.ok) {
            throw new Error("Не удалось получить фотографии");
        }

        const data = await response.json();
        const pages = Object.values(data.query?.pages || {});

        return pages
            .map(page => ({
                url: page.imageinfo?.[0]?.thumburl,
                title: page.title || "",
            }))
            .filter(image => image.url);
    })();

    imageCache.set(query, request);

    try {
        return await request;
    } catch (error) {
        imageCache.delete(query);
        console.warn(`Ошибка поиска фотографий "${query}":`, error);
        return [];
    }
}

function isCarPhoto(image) {
    const title = image.title.toLowerCase();

    const excludedWords = [
        "logo",
        "emblem",
        "badge",
        "award",
        "trophy",
        "dealership",
        "showroom",
        "interior",
        "dashboard",
        "engine",
        "wheel",
        "steering",
        "poster",
        "brochure",
        "advertisement",
        "screenshot",
        "diagram",
        "drawing",
        "illustration",
        "toy",
        "model car",
        "scale model",
    ];

    return !excludedWords.some(word => title.includes(word));
}


function normalizeText(value) {
    return String(value || "")
        .toLowerCase()
        .replace(/[^a-zа-яё0-9]+/gi, " ")
        .trim();
}


function getImageScore(image, firm, model) {
    const title = normalizeText(image.title);
    const normalizedFirm = normalizeText(firm);
    const normalizedModel = normalizeText(model);

    let score = 0;

    if (normalizedFirm && title.includes(normalizedFirm)) {
        score += 10;
    }

    if (normalizedModel && title.includes(normalizedModel)) {
        score += 20;
    }

    if (title.includes("car") || title.includes("automobile")) {
        score += 2;
    }

    return score;
}

// --------------------------------------------------
// Общий запас фотографий
// --------------------------------------------------

async function loadFallbackImages() {
    if (fallbackImages.length > 0) {
        return fallbackImages;
    }

    const queries = [
        "car exterior photograph",
        "sedan automobile exterior",
        "sports car exterior photograph",
        "SUV exterior automobile",
        "classic automobile photograph",
        "hatchback car exterior",
        "electric car exterior",
        "luxury automobile exterior",
        "racing car photograph",
        "coupe car exterior",
        "convertible automobile exterior",
        "station wagon automobile",
    ];

    const results = await Promise.all(
        queries.map(query => searchCommonsImages(query, 50))
    );

    const uniqueImages = new Map();

    for (const images of results) {
        for (const image of images) {
            if (isCarPhoto(image)) {
                uniqueImages.set(image.url, image);
            }
        }
    }

    fallbackImages = [...uniqueImages.values()];

    return fallbackImages;
}


// --------------------------------------------------
// Назначение фотографии карточке
// --------------------------------------------------

function getUnusedFallbackImage() {
    if (fallbackImages.length === 0) {
        return null;
    }

    for (let i = 0; i < fallbackImages.length; i++) {
        const image = fallbackImages[
            (fallbackIndex + i) % fallbackImages.length
        ];

        if (!usedImages.has(image.url)) {
            usedImages.add(image.url);

            fallbackIndex =
                (fallbackIndex + i + 1) % fallbackImages.length;

            return image;
        }
    }

    const image = fallbackImages[
        fallbackIndex % fallbackImages.length
    ];

    fallbackIndex++;

    return image;
}


async function findCarImage(car) {
    const firm = car.firm || "";
    const model = car.model || "";

    const queries = [
        `"${firm} ${model}" automobile`,
        `"${firm} ${model}" car`,
        `${firm} ${model} exterior`,
        `${firm} automobile exterior`,
    ];

    for (const query of queries) {
        const images = await searchCommonsImages(query, 20);

        const candidates = images
            .filter(isCarPhoto)
            .filter(image => !usedImages.has(image.url))
            .map(image => ({
                ...image,
                score: getImageScore(image, firm, model),
            }))
            .sort((a, b) => b.score - a.score);

        if (candidates.length > 0) {
            const image = candidates[0];

            usedImages.add(image.url);

            return image;
        }
    }

    return getUnusedFallbackImage();
}


async function findCarImage(car) {
    const firm = car.firm || "";
    const model = car.model || "";

    const queries = [
        `${firm} ${model} car`,
        `${firm} ${model} automobile`,
    ];

    for (const query of queries) {
        const images = await searchCommonsImages(query, 10);

        const image = images.find(url => !usedImages.has(url));

        if (image) {
            usedImages.add(image);
            return image;
        }
    }

    return getUnusedFallbackImage();
}


async function setCarImage(image, car) {
    image.style.visibility = "hidden";

    const selectedImage = await findCarImage(car);

    if (!selectedImage) {
        image.alt = "Фотография автомобиля недоступна";
        image.style.visibility = "visible";
        return;
    }

    image.src = selectedImage.url;

    image.onload = () => {
        image.style.visibility = "visible";
    };

    image.onerror = () => {
        const replacement = getUnusedFallbackImage();

        if (replacement && replacement.url !== selectedImage.url) {
            image.src = replacement.url;
        } else {
            image.alt = "Не удалось загрузить фотографию";
            image.style.visibility = "visible";
        }
    };
}


// --------------------------------------------------
// Создание HTML-элементов
// --------------------------------------------------

function createElement(tag, className, text = "") {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== null && text !== undefined) {
        element.textContent = text;
    }

    return element;
}


function renderCar(car) {
    const card = createElement("article", "car-card");

    const image = createElement("img", "car-image");
    image.alt = `${car.firm} ${car.model}`;
    image.loading = "lazy";
    image.style.visibility = "hidden";

    const title = createElement(
        "h3",
        "car-title",
        `${car.firm} ${car.model}`
    );

    const id = createElement(
        "p",
        "car-id",
        `ID: ${car.id}`
    );

    const details = createElement("div", "car-details");

    const fields = [
        ["Год выпуска", car.year],
        ["Мощность", car.power],
        ["Цвет", car.color],
        ["Дилер", car.dealer],
    ];

    for (const [label, value] of fields) {
        const detail = createElement("p");

        detail.append(
            createElement("span", "detail-label", `${label}: `),
            createElement(
                "span",
                "detail-value",
                value === null || value === undefined || value === ""
                    ? "Не указано"
                    : String(value)
            )
        );

        details.append(detail);
    }

    const price = createElement(
        "p",
        "car-price",
        `${car.price} ₽`
    );

    const actions = createElement("div", "card-actions");

    const editButton = createElement(
        "button",
        "button-secondary",
        "Редактировать"
    );

    editButton.type = "button";
    editButton.addEventListener("click", () => {
        renderEditForm(card, car);
    });

    const deleteButton = createElement(
        "button",
        "button-danger",
        "Удалить"
    );

    deleteButton.type = "button";
    deleteButton.addEventListener("click", () => {
        deleteCar(car.id);
    });

    actions.append(editButton, deleteButton);

    card.append(
        image,
        title,
        id,
        details,
        price,
        actions
    );

    // Фотография загружается после создания карточки.
    setCarImage(image, car);

    return card;
}


// --------------------------------------------------
// Редактирование автомобиля
// --------------------------------------------------

function renderEditForm(card, car) {
    const form = createElement("form", "edit-form");

    const fields = [
        ["Марка", "firm", car.firm],
        ["Модель", "model", car.model],
        ["Год выпуска", "year", car.year],
        ["Мощность", "power", car.power],
        ["Цвет", "color", car.color],
        ["Цена", "price", car.price],
        ["ID дилера", "dealer", car.dealer],
    ];

    const inputs = {};

    for (const [labelText, name, value] of fields) {
        const label = createElement("label", "", labelText);

        const input = createElement("input");

        input.name = name;
        input.value = value ?? "";
        input.required = name !== "dealer";

        if (["year", "power", "price", "dealer"].includes(name)) {
            input.type = "number";
        } else {
            input.type = "text";
        }

        if (name === "dealer") {
            input.placeholder = "Оставьте пустым, если дилера нет";
        }

        label.append(input);
        form.append(label);

        inputs[name] = input;
    }

    const actions = createElement("div", "card-actions");

    const saveButton = createElement(
        "button",
        "button-secondary",
        "Сохранить"
    );

    saveButton.type = "submit";

    const cancelButton = createElement(
        "button",
        "button-danger",
        "Отмена"
    );

    cancelButton.type = "button";

    cancelButton.addEventListener("click", () => {
        card.replaceWith(renderCar(car));
    });

    actions.append(saveButton, cancelButton);
    form.append(actions);

    form.addEventListener("submit", async event => {
        event.preventDefault();

        const updatedCar = {
            firm: inputs.firm.value.trim(),
            model: inputs.model.value.trim(),
            year: Number(inputs.year.value),
            power: Number(inputs.power.value),
            color: inputs.color.value.trim(),
            price: inputs.price.value,
            dealer: inputs.dealer.value.trim()
                ? Number(inputs.dealer.value)
                : null,
        };

        try {
            await apiRequest(`${API_URL}${car.id}/`, {
                method: "PUT",
                body: JSON.stringify(updatedCar),
            });

            await loadCars();
            updateSearchResult();

            if (catalogMessage) {
                catalogMessage.textContent = "Автомобиль обновлён.";
            }
        } catch (error) {
            alert(`Не удалось сохранить изменения: ${error.message}`);
        }
    });

    card.replaceChildren(form);
}


// --------------------------------------------------
// Загрузка каталога
// --------------------------------------------------

async function loadCars() {
    if (catalogMessage) {
        catalogMessage.textContent = "Загрузка автомобилей...";
    }

    if (apiStatus) {
        apiStatus.textContent = "Проверка API...";
    }

    try {
        const data = await apiRequest(API_URL);

        const cars = Array.isArray(data)
            ? data
            : data.results || [];

        carsList.replaceChildren();

        // Перед новым распределением фотографий
        // очищаем список уже использованных URL.
        usedImages.clear();
        fallbackIndex = 0;

        if (catalogMessage) {
            catalogMessage.textContent =
                `Найдено автомобилей: ${cars.length}`;
        }

        if (apiStatus) {
            apiStatus.textContent = "API доступен";
        }

        if (cars.length === 0) {
            carsList.append(
                createElement("p", "empty-state", "Автомобили не найдены.")
            );
            return;
        }

        // Сначала получаем общий запас фотографий.
        await loadFallbackImages();

        // Затем создаём карточки.
        for (const car of cars) {
            carsList.append(renderCar(car));
        }
    } catch (error) {
        if (catalogMessage) {
            catalogMessage.textContent =
                `Ошибка загрузки каталога: ${error.message}`;
        }

        if (apiStatus) {
            apiStatus.textContent = "API недоступен";
        }
    }
}


// --------------------------------------------------
// Поиск автомобиля по ID
// --------------------------------------------------

async function searchCar(id) {
    if (searchMessage) {
        searchMessage.textContent = "Поиск...";
    }

    searchResult.replaceChildren();

    try {
        const car = await apiRequest(`${API_URL}${id}/`);

        searchResult.append(renderCar(car));

        if (searchMessage) {
            searchMessage.textContent = "Автомобиль найден.";
        }
    } catch (error) {
        if (error.status === 404) {
            if (searchMessage) {
                searchMessage.textContent =
                    `Автомобиль с ID ${id} не найден.`;
            }
        } else if (searchMessage) {
            searchMessage.textContent =
                `Ошибка поиска: ${error.message}`;
        }
    }
}


// --------------------------------------------------
// Обновление результата поиска
// --------------------------------------------------

async function updateSearchResult() {
    if (!searchId || !searchId.value.trim()) {
        return;
    }

    await searchCar(searchId.value.trim());
}


// --------------------------------------------------
// Удаление автомобиля
// --------------------------------------------------

async function deleteCar(id) {
    const confirmed = confirm(
        `Вы действительно хотите удалить автомобиль с ID ${id}?`
    );

    if (!confirmed) {
        return;
    }

    try {
        await apiRequest(`${API_URL}${id}/`, {
            method: "DELETE",
        });

        await loadCars();

        if (searchId && searchId.value.trim() === String(id)) {
            searchResult.replaceChildren();

            if (searchMessage) {
                searchMessage.textContent =
                    "Автомобиль удалён.";
            }
        }
    } catch (error) {
        alert(`Не удалось удалить автомобиль: ${error.message}`);
    }
}


// --------------------------------------------------
// Обработчики событий
// --------------------------------------------------

if (searchForm) {
    searchForm.addEventListener("submit", event => {
        event.preventDefault();

        const id = searchId.value.trim();

        if (!id) {
            searchMessage.textContent =
                "Введите ID автомобиля.";
            return;
        }

        searchCar(id);
    });
}


if (showAllButton) {
    showAllButton.addEventListener("click", () => {
        searchResult.replaceChildren();

        if (searchMessage) {
            searchMessage.textContent = "";
        }

        searchId.value = "";
    });
}


if (refreshButton) {
    refreshButton.addEventListener("click", loadCars);
}


// --------------------------------------------------
// Запуск приложения
// --------------------------------------------------

loadCars();
