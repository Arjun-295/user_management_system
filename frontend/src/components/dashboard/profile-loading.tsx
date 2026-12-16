export default function ProfileLoading() {
  return (
    <section
      className="rounded-xl border bg-white p-6 shadow-sm"
      aria-busy="true"
    >
      <h2 className="mb-5 text-lg font-semibold">Your Profile</h2>
      <p role="status" className="text-sm text-gray-500">
        Loading profile...
      </p>
    </section>
  );
}
