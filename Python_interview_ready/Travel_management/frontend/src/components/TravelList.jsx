function TravelList({ travels, onEdit, onDelete }) {
  if (!travels.length) {
    return <p>No destinations found.</p>;
  }

  return (
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Country</th>
          <th>Price</th>
          <th>Rating</th>
          <th>Available</th>
          <th>Actions</th>
        </tr>
      </thead>

      <tbody>
        {travels.map((travel) => (
          <tr key={travel.id}>
            <td>{travel.id}</td>
            <td>{travel.name}</td>
            <td>{travel.country}</td>
            <td>₹{travel.price.toLocaleString("en-IN")}</td>
            <td>{travel.rating}</td>
            <td>{travel.available ? "Yes" : "No"}</td>

            <td>
              <button onClick={() => onEdit(travel)}>
                Edit
              </button>

              <button onClick={() => onDelete(travel.id)}>
                Delete
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default TravelList;