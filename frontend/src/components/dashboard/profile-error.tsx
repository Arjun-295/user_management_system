interface ProfileErrorProps {
  message: string;
}

export default function ProfileError({ message }: ProfileErrorProps) {
  return (
    <section className="rounded-xl border bg-white p-6 shadow-sm">
      <h2 className="mb-5 text-lg font-semibold">Your Profile</h2>
      <p role="alert" className="text-sm text-red-600">
        {message}
      </p>
    </section>
  );
}
