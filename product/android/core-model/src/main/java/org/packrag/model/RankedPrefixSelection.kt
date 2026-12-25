package org.packrag.model

/** Ranked complete-group prefixes, matching the host six-chunk diagnostic baseline.
 * Groups contain retrieved members only: this does not fetch missing article text. */
object RankedPrefixSelection {
    fun select(items:List<SelectionItem>,groups:Map<String,String>,chunkCap:Int,prefillCap:Int,
        measure:(List<String>)->Pair<Int,Int>):SelectionPlan {
        require(chunkCap>0 && prefillCap>0)
        if(items.map{it.key}.distinct().size!=items.size || items.map{it.position}.distinct().size!=items.size
            || items.any{it.position<1 || it.key !in groups}) throw SelectionFailure("INVALID_SELECTION_POOL")
        val ordered=items.sortedBy{it.position}
        val grouped=ordered.groupBy{groups.getValue(it.key)}.values
        val prefixes=mutableListOf<List<String>>()
        var keys=emptyList<String>()
        for(group in grouped) {
            if(keys.size+group.size>chunkCap) break
            keys=keys+group.map{it.key};prefixes.add(keys)
        }
        var chosen=emptyList<String>();var cost:Pair<Int,Int>?=null
        for(prefix in prefixes.asReversed()) {
            val trial=measure(prefix)
            if(minOf(trial.first,trial.second)<0) throw SelectionFailure("INVALID_SELECTION_COST")
            if(trial.second<=prefillCap) { chosen=prefix;cost=trial;break }
        }
        val selected=chosen.toSet()
        val canonical=ordered.filter{it.key in selected}.map{it.canonical}.toSet()
        for(item in ordered.filter{it.key in selected}) {
            if(!item.resolved) throw SelectionFailure("LEGAL_CONFLICT_UNRESOLVED")
            if(!canonical.containsAll(item.required)) throw SelectionFailure("INCOMPLETE_LEGAL_CONFLICT_EVIDENCE")
        }
        val state=if(chosen.isEmpty()) "INPUT_TOO_LONG" else "READY"
        return ownedSelection(SelectionPlan(chosen,ordered.map {
            SelectionDecision(it.key,if(it.key in selected) "RANKED_PREFIX" else "OUTSIDE_FITTING_GROUP_PREFIX",
                chosen,evidenceTokens=cost?.first,prefillTokens=cost?.second)
        },ordered.filter{it.key in selected}.map{it.source}.distinct(),state))
    }
}
