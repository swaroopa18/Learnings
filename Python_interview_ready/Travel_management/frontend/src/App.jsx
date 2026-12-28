import { useState, useEffect } from "react";

import TravelForm from "./components/TravelForm";
import TravelList from "./components/TravelList";

import {
  getTravels,
  createTravel,
  updateTravel,
  deleteTravel,
} from "./services/travelService";

import "./App.css";

function App() {
  const [travels, setTravels] = useState([]);
  const [selectedTravel, setSelectedTravel] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // READ
  const fetchTravels = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getTravels();

      setTravels(response.data);
    } catch (err) {
      setError("Failed to fetch destinations");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTravels();
  }, []);

  // CREATE and UPDATE
  const handleSubmit = async (data) => {
    try {
      setError("");

      if (selectedTravel) {
        const response = await updateTravel(
          selectedTravel.id,
          data
        );

        setTravels((prev) =>
          prev.map((travel) =>
            travel.id === selectedTravel.id
              ? response.data
              : travel
          )
        );
      } else {
        const response = await createTravel(data);

        setTravels((prev) => [...prev, response.data]);
      }

      setSelectedTravel(null);

      return true;
    } catch (err) {
      setError("Failed to save destination");
      return false;
    }
  };

  // DELETE
  const handleDelete = async (id) => {
    if (!window.confirm("Delete this destination?")) {
      return;
    }

    try {
      setError("");

      await deleteTravel(id);

      setTravels((prev) =>
        prev.filter((travel) => travel.id !== id)
      );

      if (selectedTravel?.id === id) {
        setSelectedTravel(null);
      }
    } catch (err) {
      setError("Failed to delete destination");
    }
  };

  return (
    <div className="container">
      <h1>Travel Management</h1>

      {error && <p className="error">{error}</p>}

      <TravelForm
        selectedTravel={selectedTravel}
        onSubmit={handleSubmit}
        onCancel={() => setSelectedTravel(null)}
      />

      <h2>Travel Destinations</h2>

      {loading ? (
        <p>Loading destinations...</p>
      ) : (
        <TravelList
          travels={travels}
          onEdit={setSelectedTravel}
          onDelete={handleDelete}
        />
      )}
    </div>
  );
}

export default App;