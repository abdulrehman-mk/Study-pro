export default function PageHeader({ eyebrow, title, description, actions, back }) {
  return (
    <header className="page-header">
      <div className="page-header-text">
        {back}
        {eyebrow && <p className="page-eyebrow">{eyebrow}</p>}
        <h1 className="page-title">{title}</h1>
        {description && <p className="page-description">{description}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </header>
  )
}
