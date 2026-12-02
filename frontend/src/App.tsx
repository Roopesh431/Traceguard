
import { useEffect, useState } from "react";
import { checkBackend } from "./services/health";

function App() {
    const [status, setStatus] = useState("Checking...");
    const [error, setError] = useState("");

    useEffect(() => {
        checkBackend()
            .then((data) => {
                setStatus(data.message);
            })
            .catch(() => {
                setStatus("Backend unavailable");
                setError("Please start the FastAPI server.");
            });
    }, []);

    return (
        <div style={{
            minHeight: "100vh",
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            alignItems: "center",
            background: "#101827",
            color: "white",
            fontFamily: "Arial"
        }}>
            <h1>TRACEGUARD</h1>
            <p>Digital Content Forensics Platform</p>

            <h3>Backend Status</h3>
            <p>{status}</p>

            {error && <p>{error}</p>}
        </div>
    );
}

export default App;
