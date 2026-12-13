// Degree program: a list of common programs, or "Other" with a text box.
import { PROGRAM_GROUPS } from '../lib/programs'

export default function ProgramField({ select, custom, onSelect, onCustom, idPrefix = 'program' }) {
  return (
    <>
      <div className="field">
        <label htmlFor={`${idPrefix}-select`}>Degree program</label>
        <select id={`${idPrefix}-select`} className="input" value={select} onChange={(e) => onSelect(e.target.value)}>
          {PROGRAM_GROUPS.map((g) => (
            <optgroup key={g.group} label={g.group}>
              {g.programs.map((p) => <option key={p} value={p}>{p}</option>)}
            </optgroup>
          ))}
          <option value="Other">Other (type it in)</option>
        </select>
      </div>
      {select === 'Other' && (
        <div className="field">
          <label htmlFor={`${idPrefix}-custom`}>Your program</label>
          <input id={`${idPrefix}-custom`} className="input" value={custom} onChange={(e) => onCustom(e.target.value)}
            maxLength={100} placeholder="e.g. BS Bioinformatics" autoFocus />
        </div>
      )}
    </>
  )
}
