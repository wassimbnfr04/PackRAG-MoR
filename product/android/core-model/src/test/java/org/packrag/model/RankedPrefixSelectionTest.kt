package org.packrag.model

import org.junit.Assert.*
import org.junit.Test

class RankedPrefixSelectionTest {
    private fun rows(n:Int)=List(n){i->SelectionItem("k$i",i+1,"source$i" to "hash$i","source$i",SelectionValue(1,.9,0,.8),"r")}
    @Test fun sixPhysicalChunksPreserveRankAndIgnoreCallerOrder() {
        val items=rows(9);val groups=items.associate{it.key to it.key}
        for(pool in listOf(items,items.reversed())) {
            val plan=RankedPrefixSelection.select(pool,groups,6,2400){it.size*100 to it.size*100+200}
            assertEquals(items.take(6).map{it.key},plan.keys);assertEquals("READY",plan.admission)
        }
    }
    @Test fun completeGroupsNeverSplitOrSkipToLowerRankedEvidence() {
        val items=rows(8);val groups=items.associate{it.key to if(it.position in 5..7) "large" else it.key}
        val plan=RankedPrefixSelection.select(items,groups,6,2400){it.size*100 to it.size*100+200}
        assertEquals(items.take(4).map{it.key},plan.keys)
        val costs=mapOf(1 to 2100,2 to 2450,3 to 2350)
        val prefix=RankedPrefixSelection.select(items.take(3),groups,6,2400){0 to costs.getValue(it.size)}
        assertEquals(3,prefix.keys.size) // Measure rendered prefixes; do not assume additive costs.
    }
    @Test fun budgetFallsBackToWholeGroupsAndMissingCompanionsFailClosed() {
        val items=rows(8);val groups=items.associate{it.key to it.key}
        assertEquals(5,RankedPrefixSelection.select(items,groups,6,2400){0 to it.size*400+200}.keys.size)
        val missing=items.take(1).map{it.copy(required=listOf("missing" to "missing"))}
        assertEquals("INCOMPLETE_LEGAL_CONFLICT_EVIDENCE",assertThrows(SelectionFailure::class.java){
            RankedPrefixSelection.select(missing,groups,6,2400){100 to 200}
        }.state)
        assertEquals("INPUT_TOO_LONG",RankedPrefixSelection.select(items,groups,6,2400){0 to 2500}.admission)
    }
}
