
const regionDistricts = {
    'Greater Accra': ['Accra Metropolitan', 'Tema Metropolitan', 'Adenta', 'Ga East', 'Ga West', 'Ga South', 'Ledzokuku', 'Krowor'],
    'Ashanti': ['Kumasi Metropolitan', 'Oforikrom', 'Asokwa', 'Kwadaso', 'Suame', 'Manhyia North', 'Manhyia South'],
    'Western': ['Sekondi-Takoradi', 'Ahanta West', 'Nzema East', 'Ellembelle', 'Jomoro'],
    'Eastern': ['New Juaben South', 'Akuapem North', 'Birim Central', 'Fanteakwa', 'Kwahu West'],
    'Central': ['Cape Coast Metropolitan', 'Komenda-Edina-Eguafo', 'Mfantsiman', 'Agona East'],
    'Volta': ['Ho Municipal', 'Hohoe', 'Keta', 'South Tongu', 'North Tongu'],
    'Northern': ['Tamale Metropolitan', 'Sagnarigu', 'Tolon', 'Kumbungu'],
    'Upper East': ['Bolgatanga Municipal', 'Bongo', 'Builsa North', 'Kassena-Nankana'],
    'Upper West': ['Wa Municipal', 'Jirapa', 'Lawra', 'Nadowli-Kaleo'],
    'Brong-Ahafo': ['Sunyani Municipal', 'Berekum', 'Dormaa', 'Techiman']
};

document.getElementById('region').addEventListener('change', function () {
    const distSelect = document.getElementById('district');
    distSelect.innerHTML = '<option value="">— Select District —</option>';
    const districts = regionDistricts[this.value] || [];
    districts.forEach(function (d) {
        const opt = document.createElement('option');
        opt.value = d;
        opt.textContent = d;
        distSelect.appendChild(opt);
    });
});
