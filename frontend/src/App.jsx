import { useCallback, useEffect, useState } from "react";
import { useAuth } from "./context/AuthContext";
import { itineraryAPI } from "./services/api";
import AuthModal from "./components/AuthModal";
import "./index.css";

const destinations = [
  {
    name: "Manali",
    state: "Himachal Pradesh",
    category: "Mountains",
    image: "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=900",
    description: "Mountain escapes and peaceful valleys.",
    price: "From ₹5,000"
  },
  {
    name: "Jaipur",
    state: "Rajasthan",
    category: "Heritage",
    image: "https://images.unsplash.com/photo-1599661046827-dacff0c0f09a?w=900",
    description: "Royal architecture and vibrant culture.",
    price: "From ₹4,000"
  },
  {
    name: "Kerala",
    state: "Kerala",
    category: "Nature",
    image: "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=900",
    description: "Backwaters, greenery and slow travel.",
    price: "From ₹7,000"
  },
  {
    name: "Varanasi",
    state: "Uttar Pradesh",
    category: "Culture",
    image: "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?w=900",
    description: "Ancient traditions along the Ganges.",
    price: "From ₹3,500"
  }
];

const interestOptions = [
  "Nature",
  "Adventure",
  "Local Food",
  "Culture",
  "History",
  "Spirituality",
  "Shopping",
  "Wildlife",
  "Photography",
  "Beaches"
];


function decodeHtmlEntities(value = "") {
  const textarea = document.createElement("textarea");
  textarea.innerHTML = String(value);
  return textarea.value;
}

function parseSavedActivity(activity) {
  const notes = decodeHtmlEntities(activity.notes || "");

  const match = notes.match(
    /Activity:\s*([\s\S]*?)\s+Description:\s*([\s\S]*?)\s+Location:\s*([\s\S]*?)\s+Estimated cost:\s*INR\s*([\d,.]+)/i
  );

  if (match) {
    return {
      name: match[1].trim(),
      description: match[2].trim(),
      location: match[3].trim(),
      estimatedCost: Number(match[4].replace(/,/g, "")),
    };
  }

  return {
    name: decodeHtmlEntities(activity.name || "Travel activity"),
    description: notes || decodeHtmlEntities(activity.description || ""),
    location: decodeHtmlEntities(activity.location || ""),
    estimatedCost: Number(activity.estimated_cost || 0),
  };
}

function App() {
  const { user, loading: authLoading, logout } = useAuth();

  const [menuOpen, setMenuOpen] = useState(false);
  const [showAuth, setShowAuth] = useState(false);
  const [showTrips, setShowTrips] = useState(false);

  const [destination, setDestination] = useState("");
  const [startingLocation, setStartingLocation] = useState("Chandigarh");
  const [days, setDays] = useState("3");
  const [budget, setBudget] = useState("15000");
  const [travellers, setTravellers] = useState("2");
  const [startDate, setStartDate] = useState("");
  const [travelStyle, setTravelStyle] = useState("budget");
  const [interests, setInterests] = useState([
    "Nature",
    "Adventure",
    "Local Food"
  ]);
  const [provider, setProvider] = useState("azure");

  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [itinerary, setItinerary] = useState(null);

  const [trips, setTrips] = useState([]);
  const [tripsLoading, setTripsLoading] = useState(false);
  const [selectedTrip, setSelectedTrip] = useState(null);

  const scrollToPlanner = () => {
    document.getElementById("planner")?.scrollIntoView({
      behavior: "smooth"
    });
    setMenuOpen(false);
  };

  const loadTrips = useCallback(async () => {
    try {
      setTripsLoading(true);
      const result = await itineraryAPI.getAll();
      setTrips(Array.isArray(result) ? result : result.items || []);
    } catch (err) {
      setError(err.message || "Unable to load saved trips.");
    } finally {
      setTripsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!user || !showTrips) {
      return;
    }

    const timer = window.setTimeout(() => {
      void loadTrips();
    }, 0);

    return () => window.clearTimeout(timer);
  }, [user, showTrips, loadTrips]);

  const toggleInterest = (interest) => {
    setInterests((current) =>
      current.includes(interest)
        ? current.filter((item) => item !== interest)
        : current.length < 10
          ? [...current, interest]
          : current
    );
  };

  const handlePlanner = async (event) => {
    event.preventDefault();
    setError("");
    setItinerary(null);

    if (!user) {
      setShowAuth(true);
      setError("Please log in before generating your itinerary.");
      return;
    }

    const payload = {
      destination: destination.trim(),
      starting_location: startingLocation.trim(),
      duration_days: Number(days),
      budget: Number(budget),
      travellers: Number(travellers),
      travel_style: travelStyle,
      interests,
      provider
    };

    if (startDate) {
      payload.start_date = startDate;
    }

    try {
      setGenerating(true);

      const result = await itineraryAPI.generate(payload);

      setItinerary(result);

      setTimeout(() => {
        document.getElementById("itinerary-results")?.scrollIntoView({
          behavior: "smooth",
          block: "start"
        });
      }, 100);

    } catch (err) {
      setError(err.message || "Unable to generate itinerary.");
    } finally {
      setGenerating(false);
    }
  };

  const openTrip = async (tripId) => {
    try {
      setError("");
      const result = await itineraryAPI.getById(tripId);
      setSelectedTrip(result);
    } catch (err) {
      setError(err.message || "Unable to load trip details.");
    }
  };

  const deleteTrip = async (tripId) => {
    if (!window.confirm("Are you sure you want to delete this trip?")) {
      return;
    }

    try {
      await itineraryAPI.delete(tripId);
      setTrips((current) => current.filter((trip) => trip.id !== tripId));
      setSelectedTrip(null);
      setError("");
    } catch (err) {
      setError(err.message || "Unable to delete trip.");
    }
  };


  return (
    <div className="app">
      <header className="navbar">
        <a href="#home" className="brand">
          <span className="brand-icon">✦</span>
          <span>Let's Travel <b>India</b></span>
          <small>AI</small>
        </a>

        <button
          className="menu-toggle"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle navigation"
        >
          {menuOpen ? "✕" : "☰"}
        </button>

        <nav className={menuOpen ? "nav-links open" : "nav-links"}>
          <a href="#home" onClick={() => setMenuOpen(false)}>Home</a>
          <a href="#destinations" onClick={() => setMenuOpen(false)}>Explore India</a>
          <a href="#planner" onClick={() => setMenuOpen(false)}>AI Planner</a>
          <a href="#about" onClick={() => setMenuOpen(false)}>About</a>

          {user && (
            <button
              className="mobile-trips-button"
              onClick={() => {
                setShowTrips(true);
                setMenuOpen(false);
              }}
            >
              My Trips
            </button>
          )}
        </nav>

        <div className="nav-account">
          {authLoading ? (
            <span className="account-loading">Loading...</span>
          ) : user ? (
            <>
              <button
                className="account-user"
                onClick={() => setShowTrips(true)}
              >
                {user.full_name}
              </button>
              <button className="nav-login" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <button className="nav-login" onClick={() => setShowAuth(true)}>
              Login
            </button>
          )}

          <button className="nav-cta" onClick={scrollToPlanner}>
            Plan my trip <span>↗</span>
          </button>
        </div>
      </header>

      <main>
        <section className="hero" id="home">
          <div className="hero-image"></div>
          <div className="hero-overlay"></div>

          <div className="hero-content">
            <div className="eyebrow">
              <span className="live-dot"></span>
              YOUR AI-POWERED INDIA TRAVEL COMPANION
            </div>

            <h1>
              Discover India.<br />
              <span>Travel Smarter.</span>
            </h1>

            <p>
              From Himalayan escapes to coastal adventures,
              create personalised travel experiences across India
              with the power of AI.
            </p>

            <div className="hero-actions">
              <button className="primary-btn" onClick={scrollToPlanner}>
                Create my itinerary <span>→</span>
              </button>
              <a href="#destinations" className="secondary-btn">
                Explore destinations
              </a>
            </div>

            <div className="hero-trust">
              <span>✦ AI-powered planning</span>
              <span>✦ Personalised journeys</span>
              <span>✦ Budget-aware trips</span>
            </div>
          </div>

          <div className="hero-caption">
            <span>01 / EXPLORE INDIA</span>
            <span>Made for curious travellers</span>
          </div>
        </section>

        <section className="intro-strip">
          <div>
            <span className="strip-label">ONE COUNTRY. ENDLESS JOURNEYS.</span>
            <h2>India has a story for every traveller.</h2>
          </div>
          <p>
            Tell us what you love. Our AI helps turn your travel ideas
            into a structured journey.
          </p>
        </section>

        <section className="destinations section" id="destinations">
          <div className="section-heading">
            <div>
              <span className="section-label">FIND YOUR NEXT ESCAPE</span>
              <h2>Explore incredible India</h2>
              <p>Discover places worth travelling for.</p>
            </div>
            <span className="section-count">01 — 04</span>
          </div>

          <div className="destination-grid">
            {destinations.map((place, index) => (
              <article className="destination-card" key={place.name}>
                <div className="destination-image">
                  <img
                    src={place.image}
                    alt={`${place.name}, ${place.state}`}
                    loading="lazy"
                  />
                  <span className="place-number">0{index + 1}</span>
                  <span className="place-category">{place.category}</span>
                </div>
                <div className="destination-info">
                  <div>
                    <h3>{place.name}</h3>
                    <p>{place.state}</p>
                  </div>
                  <span className="place-arrow">↗</span>
                </div>
                <p className="place-description">{place.description}</p>
                <div className="place-footer">
                  {place.price} <span>Estimated</span>
                </div>
                <button
                  className="destination-plan"
                  onClick={() => {
                    setDestination(`${place.name}, ${place.state}`);
                    scrollToPlanner();
                  }}
                >
                  Plan this trip →
                </button>
              </article>
            ))}
          </div>
        </section>

        <section className="planner-section" id="planner">
          <div className="planner-intro">
            <span className="section-label">YOUR JOURNEY STARTS HERE</span>
            <h2>Let's plan something <em>unforgettable.</em></h2>
            <p>
              Share a few details. Our AI itinerary engine will help
              create a personalised travel plan for your journey.
            </p>

            <div className="planner-points">
              <div><span>01</span> Your travel preferences</div>
              <div><span>02</span> AI-generated itinerary</div>
              <div><span>03</span> Budget estimates and activities</div>
            </div>
          </div>

          <form className="planner-card" onSubmit={handlePlanner}>
            <div className="planner-card-heading">
              <div>
                <span className="section-label">AI TRIP BUILDER</span>
                <h3>Design your journey</h3>
              </div>
              <span className="ai-badge">✦ AI POWERED</span>
            </div>

            <label>
              Where do you want to go?
              <input
                type="text"
                placeholder="e.g. Manali, Himachal Pradesh"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                minLength={2}
                required
              />
            </label>

            <label>
              Starting location
              <input
                type="text"
                value={startingLocation}
                onChange={(e) => setStartingLocation(e.target.value)}
                placeholder="e.g. Chandigarh"
                minLength={2}
                required
              />
            </label>

            <div className="form-row">
              <label>
                Duration
                <select value={days} onChange={(e) => setDays(e.target.value)}>
                  {[1, 2, 3, 4, 5, 7, 10, 14].map((n) => (
                    <option key={n} value={n}>
                      {n} {n === 1 ? "day" : "days"}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Travellers
                <select
                  value={travellers}
                  onChange={(e) => setTravellers(e.target.value)}
                >
                  {Array.from({ length: 20 }, (_, i) => i + 1).map((n) => (
                    <option key={n} value={n}>
                      {n} {n === 1 ? "traveller" : "travellers"}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="form-row">
              <label>
                Start date
                <input
                  type="date"
                  value={startDate}
                  min={new Date().toISOString().split("T")[0]}
                  onChange={(e) => setStartDate(e.target.value)}
                />
              </label>

              <label>
                Total budget (INR)
                <input
                  type="number"
                  min="1000"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                  required
                />
              </label>
            </div>

            <label>
              Travel style
              <select
                value={travelStyle}
                onChange={(e) => setTravelStyle(e.target.value)}
              >
                <option value="budget">Budget</option>
                <option value="standard">Standard</option>
                <option value="luxury">Luxury</option>
              </select>
            </label>

            <div className="interest-field">
              <span>What interests you?</span>
              <div className="interest-options">
                {interestOptions.map((interest) => (
                  <button
                    type="button"
                    key={interest}
                    className={
                      interests.includes(interest)
                        ? "interest-chip selected"
                        : "interest-chip"
                    }
                    onClick={() => toggleInterest(interest)}
                  >
                    {interests.includes(interest) ? "✓ " : "+ "}
                    {interest}
                  </button>
                ))}
              </div>
            </div>

            <label>
              AI provider
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
              >
                <option value="azure">Azure AI</option>
                <option value="groq">Groq</option>
              </select>
            </label>

            {error && (
              <p className="planner-error" role="alert">{error}</p>
            )}

            <button
              className="primary-btn planner-submit"
              type="submit"
              disabled={generating}
            >
              {generating ? "Generating your journey..." : "Generate my AI itinerary →"}
            </button>

            <p className="form-note">
              ✦ Personalised planning. Costs are estimates, not live prices.
            </p>
          </form>
        </section>

        {itinerary && (
          <section className="itinerary-results section" id="itinerary-results">
            <div className="section-heading">
              <div>
                <span className="section-label">YOUR AI-GENERATED JOURNEY</span>
                <h2>{itinerary.title}</h2>
                <p>
                  {itinerary.starting_location} → {itinerary.destination}
                  {" · "}{itinerary.duration_days} days
                  {" · "}{itinerary.travellers} travellers
                </p>
              </div>
              <span className="ai-badge">✦ {itinerary.provider}</span>
            </div>

            {itinerary.budget && (
              <div className="budget-grid">
                {[
                  ["Accommodation", itinerary.budget.accommodation],
                  ["Food", itinerary.budget.food],
                  ["Transport", itinerary.budget.transport],
                  ["Activities", itinerary.budget.activities]
                ].map(([label, amount]) => (
                  <article className="budget-card" key={label}>
                    <span>{label}</span>
                    <strong>INR {Number(amount).toLocaleString("en-IN")}</strong>
                  </article>
                ))}
                <article className="budget-card budget-total">
                  <span>Estimated total</span>
                  <strong>
                    INR {Number(itinerary.budget.total).toLocaleString("en-IN")}
                  </strong>
                </article>
              </div>
            )}

            <div className="itinerary-days">
              {itinerary.days?.map((day) => (
                <article className="itinerary-day" key={day.day_number}>
                  <div className="day-heading">
                    <span>DAY {day.day_number}</span>
                    <h3>{day.title}</h3>
                    {day.date && <span>{day.date}</span>}
                  </div>

                  <div className="activity-list">
                    {day.activities?.map((activity, index) => (
                      <div className="activity-card" key={index}>
                        <h4>{activity.name}</h4>
                        <p>{activity.description}</p>
                        {activity.location && (
                          <span>Location: {activity.location}</span>
                        )}
                        <strong>
                          INR {Number(activity.estimated_cost || 0).toLocaleString("en-IN")}
                        </strong>
                      </div>
                    ))}
                  </div>
                </article>
              ))}
            </div>

            <p className="form-note">
              {itinerary.disclaimer}
            </p>

            <button
              className="secondary-btn"
              onClick={() => {
                setItinerary(null);
                scrollToPlanner();
              }}
            >
              Create another itinerary
            </button>
          </section>
        )}

        <section className="about-section section" id="about">
          <div>
            <span className="section-label">TRAVEL MEETS INTELLIGENCE</span>
            <h2>More than a destination search.</h2>
          </div>
          <p>
            Let's Travel India AI combines intelligent itinerary generation,
            personal travel preferences and structured budget insights
            to make exploring India simpler.
          </p>
          <div className="feature-grid">
            <article>
              <span>✦ 01</span>
              <h3>Personalised AI</h3>
              <p>Journeys shaped around your interests and travel style.</p>
            </article>
            <article>
              <span>✦ 02</span>
              <h3>Budget insights</h3>
              <p>Understand estimated spending across your journey.</p>
            </article>
            <article>
              <span>✦ 03</span>
              <h3>Structured plans</h3>
              <p>Organised day-wise activities to simplify trip planning.</p>
            </article>
          </div>
        </section>
      </main>

      <footer className="footer">
        <a href="#home" className="brand">
          <span className="brand-icon">✦</span>
          <span>Let's Travel <b>India</b></span>
          <small>AI</small>
        </a>
        <p>Discover India. Plan Smarter. Travel Better.</p>
        <span>© 2026 Let's Travel India AI</span>
      </footer>

      {showAuth && (
        <AuthModal onClose={() => setShowAuth(false)} />
      )}

      {showTrips && (
        <div className="trips-backdrop" onClick={() => {
          setShowTrips(false);
          setSelectedTrip(null);
        }}>
          <section className="trips-panel" onClick={(e) => e.stopPropagation()}>
            <div className="trips-header">
              <div>
                <span className="section-label">YOUR JOURNEYS</span>
                <h2>{selectedTrip ? selectedTrip.title : "My Trips"}</h2>
              </div>
              <button
                className="auth-close"
                onClick={() => {
                  setShowTrips(false);
                  setSelectedTrip(null);
                }}
              >
                ×
              </button>
            </div>

            {selectedTrip ? (
              <>
                <button
                  className="trip-back"
                  onClick={() => setSelectedTrip(null)}
                >
                  ← Back to My Trips
                </button>

                <p>
                  {selectedTrip.starting_location} → {selectedTrip.destination}
                </p>

                <div className="itinerary-days saved-itinerary-days">
                  {selectedTrip.days?.map((day) => (
                    <article className="itinerary-day" key={day.id || day.day_number}>
                      <div className="day-heading">
                        <span>DAY {day.day_number}</span>
                        <h3>{decodeHtmlEntities(day.title).replace(/^Day\s*\d+\s*:\s*/i, "")}</h3>
                        {day.date && <span>{day.date}</span>}
                      </div>

                      <div className="activity-list">
                        {day.activities?.map((activity, index) => {
                          const parsed = parseSavedActivity(activity);

                          return (
                            <div className="activity-card saved-activity-card" key={activity.id || index}>
                              <h4>{parsed.name}</h4>

                              {parsed.description && (
                                <p>{parsed.description}</p>
                              )}

                              {parsed.location && (
                                <span className="activity-location">
                                  Location: {parsed.location}
                                </span>
                              )}

                              <strong className="activity-cost">
                                INR {parsed.estimatedCost.toLocaleString("en-IN")}
                              </strong>
                            </div>
                          );
                        })}
                      </div>
                    </article>
                  ))}
                </div>

                <button
                  className="trip-delete"
                  onClick={() => deleteTrip(selectedTrip.id)}
                >
                  Delete trip
                </button>
              </>
            ) : tripsLoading ? (
              <p>Loading your saved journeys...</p>
            ) : trips.length === 0 ? (
              <div className="empty-trips">
                <h3>No trips yet</h3>
                <p>Your generated itineraries will appear here.</p>
                <button
                  className="primary-btn"
                  onClick={() => {
                    setShowTrips(false);
                    scrollToPlanner();
                  }}
                >
                  Plan your first trip
                </button>
              </div>
            ) : (
              <div className="saved-trips-list">
                {trips.map((trip) => (
                  <article className="saved-trip-card" key={trip.id}>
                    <div>
                      <h3>{trip.title}</h3>
                      <p>{trip.destination}</p>
                      <span>
                        {trip.duration_days || "Saved"} days ·
                        {" "}₹{Number(trip.budget || 0).toLocaleString("en-IN")}
                      </span>
                    </div>
                    <button onClick={() => openTrip(trip.id)}>
                      View →
                    </button>
                  </article>
                ))}
              </div>
            )}

            {error && <p className="planner-error">{error}</p>}
          </section>
        </div>
      )}
    </div>
  );
}

export default App;
