package org.packrag.generator

import java.io.File
import org.junit.Assert.*
import org.junit.Test

class RankedGenerationPolicyTest {
    private fun bytes()=File(System.getProperty("packrag.repo"),"product/config/generation-profile-ranked-six-v1.json").readBytes()
    @Test fun demoProfileUsesPinnedFrenchInstructionsWithoutChangingLimits() {
        val demo=File(System.getProperty("packrag.repo"),"product/android/app/src/debug/assets/generation-profile-ranked-six-fr-demo-v1.json").readBytes()
        val policy=GenerationPolicy.rankedSixDemo(demo)
        assertEquals("ranked-six-6144-fr-demo-v1",policy.profileId)
        assertEquals(6144,policy.context);assertEquals(6,policy.chunks);assertEquals(2400,policy.prefill)
        assertTrue(policy.system("ignored").startsWith("Réponds brièvement dans la langue de la question."))
        assertThrows(IllegalArgumentException::class.java){GenerationPolicy.rankedSix(demo)}
        assertThrows(IllegalArgumentException::class.java){GenerationPolicy.rankedSixDemo(bytes())}
    }
    @Test fun approvedProfileUses6144WithSixChunksAndDynamicReasoningReserve() {
        val policy=GenerationPolicy.rankedSix(bytes())
        assertEquals(6144,policy.context);assertEquals(6,policy.chunks);assertEquals(2400,policy.prefill)
        val request=GenerationRequest(policy,IntArray(2400),3728,List(6){"text"})
        assertEquals(2704,request.reasoningBudget);assertNull(request.grammar)
        assertTrue(policy.system("ignored").startsWith("Answer in the language of the user's question"))
        assertThrows(IllegalArgumentException::class.java){GenerationRequest(policy,IntArray(2401),1000,emptyList())}
        assertThrows(IllegalArgumentException::class.java){GenerationRequest(policy,IntArray(2400),3744,emptyList())}
        assertThrows(IllegalArgumentException::class.java){GenerationRequest(policy,IntArray(100),1024,emptyList())}
        val altered=bytes();altered[0]=0
        assertThrows(IllegalArgumentException::class.java){GenerationPolicy.rankedSix(altered)}
    }
}
