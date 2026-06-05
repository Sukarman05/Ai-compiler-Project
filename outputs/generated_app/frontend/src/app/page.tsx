export default function Home() {
  return (
    <main className="p-8">
      <h1 className="text-3xl font-bold">Generated Application</h1>
      <section>
        <h2>Login</h2>
        <div>Component: LoginForm (form)</div>
      </section>
      <section>
        <h2>Sign Up</h2>
        <div>Component: SignupForm (form)</div>
      </section>
      <section>
        <h2>Dashboard</h2>
        <div>Component: DashboardMetrics (metric_grid)</div>
        <div>Component: DealStageDistribution (chart)</div>
      </section>
      <section>
        <h2>Contacts</h2>
        <div>Component: ContactsTable (table)</div>
        <div>Component: ContactModalForm (modal_form)</div>
      </section>
      <section>
        <h2>Companies</h2>
        <div>Component: CompaniesTable (table)</div>
        <div>Component: CompanyModalForm (modal_form)</div>
      </section>
      <section>
        <h2>Deals</h2>
        <div>Component: PipelineKanbanBoard (kanban)</div>
        <div>Component: DealModalForm (modal_form)</div>
      </section>
      <section>
        <h2>Tasks</h2>
        <div>Component: TaskCalendar (calendar)</div>
        <div>Component: TasksTable (table)</div>
        <div>Component: TaskModalForm (modal_form)</div>
      </section>
    </main>
  )
}
