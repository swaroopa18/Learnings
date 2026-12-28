import { useState, useEffect } from "react";

const initialState = {
  name: "",
  country: "",
  price: "",
  rating: "",
  available: true,
};

function TravelForm({ selectedTravel, onSubmit, onCancel }) {
  const [form, setForm] = useState(initialState);

  useEffect(() => {
    setForm(selectedTravel || initialState);
  }, [selectedTravel]);

  const handleChange = (event) => {
    const { name, value, type, checked } = event.target;

    setForm((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    const payload = {
      name: form.name,
      country: form.country,
      price: Number(form.price),
      rating: Number(form.rating),
      available: form.available,
    };

    const success = await onSubmit(payload);

    if (success) {
      setForm(initialState);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <h2>
        {selectedTravel ? "Edit Destination" : "Add Destination"}
      </h2>

      <input
        name="name"
        placeholder="Destination name"
        value={form.name}
        onChange={handleChange}
        required
      />

      <input
        name="country"
        placeholder="Country"
        value={form.country}
        onChange={handleChange}
        required
      />

      <input
        name="price"
        type="number"
        placeholder="Price"
        value={form.price}
        onChange={handleChange}
        min="0.01"
        step="0.01"
        required
      />

      <input
        name="rating"
        type="number"
        placeholder="Rating"
        value={form.rating}
        onChange={handleChange}
        min="0"
        max="5"
        step="0.1"
        required
      />

      <label>
        <input
          name="available"
          type="checkbox"
          checked={form.available}
          onChange={handleChange}
        />
        Available
      </label>

      <button type="submit">
        {selectedTravel ? "Update" : "Add"}
      </button>

      {selectedTravel && (
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
      )}
    </form>
  );
}

export default TravelForm;