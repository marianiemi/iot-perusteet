const url =
  "https://api.thingspeak.com/channels/3007336/feeds.json?api_key=BI3YE7PE7IDF5A14";

fetch(url)
  .then((response) => response.json())
  .then((data) => {
    const feeds = data.feeds;

    const temperatures = feeds.map((feed) => ({
      time: feed.created_at,
      temp: parseFloat(feed.field1),
    }));
    document.getElementById("output").textContent =
      JSON.stringify(temperatures);
  })
  .catch((error) => {
    console.error("Error fetching data:", error);
    document.getElementById("output").textContent = "Error loading data";
  });
