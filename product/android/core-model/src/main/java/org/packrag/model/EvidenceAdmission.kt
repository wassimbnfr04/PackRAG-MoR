package org.packrag.model

enum class AdmissionProfile(val id:String) {
    LEGACY("candidate-admission-v1"), FOCUSED("candidate-admission-v2"), DEVELOPMENT_RANKED("development-ranked-context-v1")
}

data class AdmissionItem(val key:String,val canonical:Pair<String,String>,val relevant:Boolean,
    val required:List<Pair<String,String>> = emptyList())
class AdmissionScopeFailure(val state:String):IllegalArgumentException(state)

/** Only declared companions extend admitted roots. Missing evidence is never invented. */
object EvidenceAdmission {
    fun focusedKeys(items:List<AdmissionItem>):List<String> {
        val byKey=items.associateBy { it.key }
        if(byKey.size!=items.size) throw AdmissionScopeFailure("INVALID_ADMISSION_POOL")
        val canonical=linkedMapOf<Pair<String,String>,String>()
        items.forEach { canonical.putIfAbsent(it.canonical,it.key) }
        val pending=items.filter { it.relevant }.map { it.key }.toMutableList()
        val included=mutableSetOf<String>()
        while(pending.isNotEmpty()) {
            val key=pending.removeAt(pending.lastIndex)
            if(!included.add(key)) continue
            byKey.getValue(key).required.forEach { pair ->
                pending.add(canonical[pair] ?: throw AdmissionScopeFailure("INCOMPLETE_LEGAL_CONFLICT_EVIDENCE"))
            }
        }
        return items.filter { it.key in included }.map { it.key }
    }
}
