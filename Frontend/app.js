const { useState, useEffect } = React;

function Dashboard() {

    const [count, setCount] = useState(0);
    const [events, setEvents] = useState([]);

    const fetchStats = async () => {
        const res = await fetch("http://localhost:8000/stats");
        const data = await res.json();
        setCount(data.people_count);
    }

    const fetchEvents = async () => {
        const res = await fetch("http://localhost:8000/events?limit=10");
        const data = await res.json();
        setEvents(data);
    }

    useEffect(() => {
        fetchStats();
        fetchEvents();

        setInterval(() => {
            fetchStats();
            fetchEvents();
        }, 2000)

    }, [])

    return (

        <div className="p-6">

            <h1 className="text-3xl font-bold mb-6 text-red-600">
                AI Campus Security Dashboard
            </h1>

            <div className="grid grid-cols-3 gap-6">

                <div className="card text-center">
                    <h2 className="text-xl font-bold">People Detected</h2>
                    <p className="text-4xl text-blue-600 mt-4">{count}</p>
                </div>

                <div className="card text-center">
                    <h2 className="text-xl font-bold">System Status</h2>
                    <p className="text-green-600 text-2xl mt-4">ACTIVE</p>
                </div>

                <div className="card text-center">
                    <h2 className="text-xl font-bold">Camera</h2>
                    <p className="text-gray-700 mt-4">Campus Cam 1</p>
                </div>

            </div>

            <div className="grid grid-cols-2 gap-6 mt-6">

                <div className="card">

                    <h2 className="text-xl font-bold mb-4">
                        Live Camera Feed
                    </h2>

                    <img
                        src="http://localhost:8000/video_feed"
                        className="rounded-lg border"
                    />

                </div>

                <div className="card">

                    <h2 className="text-xl font-bold mb-4">
                        Security Events
                    </h2>

                    <div className="max-h-80 overflow-y-scroll">

                        <table className="w-full text-left">

                            <thead>
                                <tr className="border-b">
                                    <th>Time</th>
                                    <th>Event</th>
                                    <th>Details</th>
                                </tr>
                            </thead>

                            <tbody>

                                {events.map(e => (
                                    <tr key={e.id} className="border-b">

                                        <td>
                                            {e.timestamp.substring(11, 19)}
                                        </td>

                                        <td className="font-semibold text-red-500">
                                            {e.event_type}
                                        </td>

                                        <td>
                                            {e.details}
                                        </td>

                                    </tr>
                                ))}

                            </tbody>

                        </table>

                    </div>

                </div>

            </div>

        </div>

    )

}

ReactDOM.render(<Dashboard />, document.getElementById("root"));