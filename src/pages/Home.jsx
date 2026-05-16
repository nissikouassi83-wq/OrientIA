import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import HeroSection from '../components/features/HeroSection'
import FeaturesSection from '../components/features/FeaturesSection'
import SocialProofSection from '../components/features/SocialProofSection'
import RecommendationsPreview from '../components/features/RecommendationsPreview'
import ProductModulesSection from '../components/features/ProductModulesSection'
import CVUploadForm from '../components/features/CVUploadForm'

function Home() {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="flex-1">
        <HeroSection />
        <FeaturesSection />
        <ProductModulesSection />
        <SocialProofSection />
        <RecommendationsPreview />
        <CVUploadForm />
      </main>
      <Footer />
    </div>
  )
}

export default Home
